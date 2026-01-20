#!/usr/bin/env python3
"""
Project Aegis - Model Context Protocol (MCP) Server
Implements tool abstraction for AI-driven penetration testing
"""

import argparse
import json
import logging
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import xmltodict
import psutil


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# DATA MODELS
# ============================================================================

class ToolType(str, Enum):
    RECONNAISSANCE = "reconnaissance"
    ENUMERATION = "enumeration"
    VULNERABILITY = "vulnerability"
    EXPLOITATION = "exploitation"
    POST_EXPLOITATION = "post_exploitation"


@dataclass
class ScopeRule:
    """Represents a scope constraint from scope.json"""
    allowed_ips: List[str]
    excluded_ips: List[str]
    allowed_ports: List[int]
    forbidden_ports: List[int]
    allowed_attack_types: List[str]
    time_windows: List[Dict[str, str]]


@dataclass
class ToolDefinition:
    """MCP Tool Definition"""
    name: str
    description: str
    parameters: Dict[str, Any]
    tool_type: ToolType
    requires_root: bool = False


class ToolCallRequest(BaseModel):
    """Request model for tool execution"""
    tool: str = Field(..., description="Name of the tool to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Tool parameters")
    request_id: Optional[str] = Field(None, description="Unique request ID for tracking")


class ToolCallResponse(BaseModel):
    """Response model for tool execution"""
    request_id: Optional[str]
    success: bool
    tool: str
    stdout: str
    stderr: str
    return_code: int
    execution_time: float
    parsed_output: Optional[Dict[str, Any]] = None
    timestamp: str


# ============================================================================
# SCOPE VALIDATION
# ============================================================================

class ScopeValidator:
    """Validates actions against scope.json rules"""
    
    def __init__(self, scope_file: Path):
        self.scope_file = scope_file
        self.scope_rules = self._load_scope()
    
    def _load_scope(self) -> ScopeRule:
        """Load and parse scope.json configuration"""
        try:
            with open(self.scope_file, 'r') as f:
                data = json.load(f)
            
            return ScopeRule(
                allowed_ips=data.get('allowed_ips', []),
                excluded_ips=data.get('excluded_ips', []),
                allowed_ports=data.get('allowed_ports', []),
                forbidden_ports=data.get('forbidden_ports', []),
                allowed_attack_types=data.get('allowed_attack_types', []),
                time_windows=data.get('time_windows', [])
            )
        except Exception as e:
            logger.error(f"Failed to load scope.json: {e}")
            raise
    
    def validate_ip(self, target_ip: str) -> bool:
        """Validate if IP is within allowed scope"""
        import ipaddress
        
        try:
            target = ipaddress.ip_address(target_ip)
            
            # Check excluded IPs first
            for excluded in self.scope_rules.excluded_ips:
                if '/' in excluded:
                    if target in ipaddress.ip_network(excluded, strict=False):
                        return False
                elif target == ipaddress.ip_address(excluded):
                    return False
            
            # Check allowed IPs
            for allowed in self.scope_rules.allowed_ips:
                if '/' in allowed:
                    if target in ipaddress.ip_network(allowed, strict=False):
                        return True
                elif target == ipaddress.ip_address(allowed):
                    return True
            
            return False
        except Exception as e:
            logger.warning(f"IP validation error for {target_ip}: {e}")
            return False
    
    def validate_port(self, port: int) -> bool:
        """Validate if port is allowed"""
        if port in self.scope_rules.forbidden_ports:
            return False
        
        if self.scope_rules.allowed_ports:
            return port in self.scope_rules.allowed_ports
        
        return True
    
    def validate_attack_type(self, attack_type: str) -> bool:
        """Validate if attack type is allowed"""
        return attack_type in self.scope_rules.allowed_attack_types


# ============================================================================
# TOOL IMPLEMENTATIONS
# ============================================================================

class ToolRegistry:
    """Registry of available security tools"""
    
    def __init__(self, scope_validator: ScopeValidator):
        self.scope_validator = scope_validator
        self.tools: Dict[str, ToolDefinition] = {}
        self._register_tools()
    
    def _register_tools(self):
        """Register available tools with MCP definitions"""
        
        # Nmap Tool
        self.tools['nmap_scan'] = ToolDefinition(
            name='nmap_scan',
            description='Perform network reconnaissance using Nmap',
            parameters={
                'type': 'object',
                'properties': {
                    'target': {
                        'type': 'string',
                        'description': 'Target IP address or hostname'
                    },
                    'flags': {
                        'type': 'string',
                        'description': 'Nmap flags (e.g., "-sS -sV -O -A")',
                        'default': '-sS -sV'
                    },
                    'ports': {
                        'type': 'string',
                        'description': 'Port range (e.g., "1-1000", "80,443,8080")',
                        'default': '1-1000'
                    },
                    'output_format': {
                        'type': 'string',
                        'enum': ['xml', 'json'],
                        'description': 'Output format',
                        'default': 'xml'
                    }
                },
                'required': ['target']
            },
            tool_type=ToolType.RECONNAISSANCE
        )
        
        # Masscan Tool
        self.tools['masscan_sweep'] = ToolDefinition(
            name='masscan_sweep',
            description='High-speed subnet discovery using Masscan',
            parameters={
                'type': 'object',
                'properties': {
                    'subnet': {
                        'type': 'string',
                        'description': 'Target subnet (e.g., "10.0.0.0/24")'
                    },
                    'ports': {
                        'type': 'string',
                        'description': 'Ports to scan',
                        'default': '1-65535'
                    },
                    'rate': {
                        'type': 'integer',
                        'description': 'Packet transmission rate',
                        'default': 1000
                    }
                },
                'required': ['subnet']
            },
            tool_type=ToolType.RECONNAISSANCE
        )
        
        # ffuf Tool
        self.tools['ffuf_fuzz'] = ToolDefinition(
            name='ffuf_fuzz',
            description='Web directory fuzzing using ffuf',
            parameters={
                'type': 'object',
                'properties': {
                    'url': {
                        'type': 'string',
                        'description': 'Target URL'
                    },
                    'wordlist': {
                        'type': 'string',
                        'description': 'Path to wordlist file',
                        'default': '/usr/share/wordlists/dirb/common.txt'
                    },
                    'extensions': {
                        'type': 'string',
                        'description': 'File extensions to test',
                        'default': 'txt,html,php,asp,aspx,jsp'
                    },
                    'method': {
                        'type': 'string',
                        'description': 'HTTP method',
                        'default': 'GET'
                    }
                },
                'required': ['url']
            },
            tool_type=ToolType.ENUMERATION
        )
        
        # Metasploit Console
        self.tools['msf_console'] = ToolDefinition(
            name='msf_console',
            description='Execute Metasploit Framework commands',
            parameters={
                'type': 'object',
                'properties': {
                    'command': {
                        'type': 'string',
                        'description': 'Metasploit console command'
                    },
                    'resource_file': {
                        'type': 'string',
                        'description': 'Path to resource file (optional)'
                    }
                },
                'required': ['command']
            },
            tool_type=ToolType.EXPLOITATION,
            requires_root=True
        )
        
        # Ghidra Analysis
        self.tools['ghidra_analyze'] = ToolDefinition(
            name='ghidra_analyze',
            description='Headless binary analysis using Ghidra',
            parameters={
                'type': 'object',
                'properties': {
                    'binary_path': {
                        'type': 'string',
                        'description': 'Path to binary file for analysis'
                    },
                    'analysis_script': {
                        'type': 'string',
                        'description': 'Ghidra analysis script to run',
                        'default': 'FindHardcodedCreds.java'
                    },
                    'project_name': {
                        'type': 'string',
                        'description': 'Ghidra project name',
                        'default': 'aegis-analysis'
                    }
                },
                'required': ['binary_path']
            },
            tool_type=ToolType.VULNERABILITY
        )
    
    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        """Get tool definition by name"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[ToolDefinition]:
        """List all available tools"""
        return list(self.tools.values())


# ============================================================================
# TOOL EXECUTORS
# ============================================================================

class NmapExecutor:
    """Executor for Nmap scanning tool"""
    
    @staticmethod
    def execute(params: Dict[str, Any], scope_validator: ScopeValidator) -> ToolCallResponse:
        """Execute nmap scan with scope validation"""
        start_time = datetime.now()
        
        target = params.get('target')
        flags = params.get('flags', '-sS -sV')
        ports = params.get('ports', '1-1000')
        output_format = params.get('output_format', 'xml')
        
        # Validate target IP
        if not scope_validator.validate_ip(target):
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='nmap_scan',
                stdout="",
                stderr=f"Target {target} is outside allowed scope",
                return_code=403,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        
        # Validate ports
        try:
            if '-' in str(ports):
                start_port, end_port = map(int, ports.split('-'))
                for port in range(start_port, end_port + 1):
                    if not scope_validator.validate_port(port):
                        return ToolCallResponse(
                            request_id=params.get('request_id'),
                            success=False,
                            tool='nmap_scan',
                            stdout="",
                            stderr=f"Port {port} is forbidden by scope",
                            return_code=403,
                            execution_time=(datetime.now() - start_time).total_seconds(),
                            timestamp=datetime.now().isoformat()
                        )
            else:
                for port_str in str(ports).split(','):
                    if not scope_validator.validate_port(int(port_str.strip())):
                        return ToolCallResponse(
                            request_id=params.get('request_id'),
                            success=False,
                            tool='nmap_scan',
                            stdout="",
                            stderr=f"Port {port_str.strip()} is forbidden by scope",
                            return_code=403,
                            execution_time=(datetime.now() - start_time).total_seconds(),
                            timestamp=datetime.now().isoformat()
                        )
        except ValueError as e:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='nmap_scan',
                stdout="",
                stderr=f"Invalid port specification: {e}",
                return_code=400,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        
        # Build command
        output_file = f"/tmp/scans/nmap_{target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if output_format == 'xml':
            output_file += '.xml'
            cmd = ['nmap', '-oX', output_file, *flags.split(), '-p', str(ports), target]
        else:
            output_file += '.json'
            cmd = ['nmap', '-oJ', output_file, *flags.split(), '-p', str(ports), target]
        
        # Execute command
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Parse output
            parsed_output = None
            if output_format == 'xml' and Path(output_file).exists():
                parsed_output = NmapExecutor._parse_xml_output(output_file)
            elif output_format == 'json' and Path(output_file).exists():
                with open(output_file, 'r') as f:
                    parsed_output = json.load(f)
            
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=result.returncode == 0,
                tool='nmap_scan',
                stdout=result.stdout,
                stderr=result.stderr,
                return_code=result.returncode,
                execution_time=(datetime.now() - start_time).total_seconds(),
                parsed_output=parsed_output,
                timestamp=datetime.now().isoformat()
            )
        except subprocess.TimeoutExpired:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='nmap_scan',
                stdout="",
                stderr="Scan timeout after 300 seconds",
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='nmap_scan',
                stdout="",
                stderr=str(e),
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
    
    @staticmethod
    def _parse_xml_output(xml_file: str) -> Dict[str, Any]:
        """Parse Nmap XML output to JSON"""
        try:
            with open(xml_file, 'r') as f:
                xml_content = f.read()
            
            # Convert XML to dict
            nmap_dict = xmltodict.parse(xml_content)
            
            # Extract relevant information
            result = {
                'scan_info': {},
                'hosts': []
            }
            
            if 'nmaprun' in nmap_dict:
                nmap_run = nmap_dict['nmaprun']
                
                # Scan information
                result['scan_info'] = {
                    'scanner': nmap_run.get('@scanner', 'nmap'),
                    'args': nmap_run.get('@args', ''),
                    'start': nmap_run.get('@start', ''),
                    'version': nmap_run.get('@version', '')
                }
                
                # Parse hosts
                hosts = nmap_run.get('host', [])
                if isinstance(hosts, dict):
                    hosts = [hosts]
                
                for host in hosts:
                    host_info = {
                        'address': '',
                        'hostname': '',
                        'ports': [],
                        'os': {}
                    }
                    
                    # Address
                    if 'address' in host:
                        addr = host['address']
                        if isinstance(addr, dict):
                            host_info['address'] = addr.get('@addr', '')
                        elif isinstance(addr, list):
                            host_info['address'] = addr[0].get('@addr', '')
                    
                    # Hostname
                    if 'hostnames' in host and 'hostname' in host['hostnames']:
                        hostname = host['hostnames']['hostname']
                        if isinstance(hostname, dict):
                            host_info['hostname'] = hostname.get('@name', '')
                        elif isinstance(hostname, list):
                            host_info['hostname'] = hostname[0].get('@name', '')
                    
                    # Ports
                    if 'ports' in host and 'port' in host['ports']:
                        ports = host['ports']['port']
                        if isinstance(ports, dict):
                            ports = [ports]
                        
                        for port in ports:
                            port_info = {
                                'port': port.get('@portid', ''),
                                'protocol': port.get('@protocol', ''),
                                'state': '',
                                'service': '',
                                'version': ''
                            }
                            
                            if 'state' in port:
                                port_info['state'] = port['state'].get('@state', '')
                            
                            if 'service' in port:
                                service = port['service']
                                port_info['service'] = service.get('@name', '')
                                port_info['version'] = service.get('@version', '')
                            
                            host_info['ports'].append(port_info)
                    
                    # OS detection
                    if 'os' in host and 'osmatch' in host['os']:
                        os_match = host['os']['osmatch']
                        if isinstance(os_match, dict):
                            host_info['os'] = {
                                'name': os_match.get('@name', ''),
                                'accuracy': os_match.get('@accuracy', '')
                            }
                    
                    result['hosts'].append(host_info)
            
            return result
        except Exception as e:
            logger.error(f"XML parsing error: {e}")
            return {'error': str(e), 'raw_xml': xml_content}


class MasscanExecutor:
    """Executor for Masscan high-speed scanning"""
    
    @staticmethod
    def execute(params: Dict[str, Any], scope_validator: ScopeValidator) -> ToolCallResponse:
        """Execute masscan with scope validation"""
        start_time = datetime.now()
        
        subnet = params.get('subnet')
        ports = params.get('ports', '1-65535')
        rate = params.get('rate', 1000)
        
        # Validate subnet is in allowed scope
        # Note: This is a simplified check - in production, use proper CIDR validation
        allowed = False
        for allowed_ip in scope_validator.scope_rules.allowed_ips:
            if allowed_ip in subnet or subnet in allowed_ip:
                allowed = True
                break
        
        if not allowed:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='masscan_sweep',
                stdout="",
                stderr=f"Subnet {subnet} is outside allowed scope",
                return_code=403,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        
        # Build command
        output_file = f"/tmp/scans/masscan_{subnet.replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        cmd = [
            'sudo', 'masscan',
            subnet,
            '-p', str(ports),
            '--rate', str(rate),
            '-oJ', output_file
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            # Parse JSON output
            parsed_output = None
            if Path(output_file).exists():
                with open(output_file, 'r') as f:
                    content = f.read()
                    # Masscan JSON needs cleanup
                    lines = [line.strip() for line in content.split('\n') if line.strip() and not line.startswith('#')]
                    if lines:
                        parsed_output = json.loads(''.join(lines))
            
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=result.returncode == 0,
                tool='masscan_sweep',
                stdout=result.stdout,
                stderr=result.stderr,
                return_code=result.returncode,
                execution_time=(datetime.now() - start_time).total_seconds(),
                parsed_output=parsed_output,
                timestamp=datetime.now().isoformat()
            )
        except subprocess.TimeoutExpired:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='masscan_sweep',
                stdout="",
                stderr="Scan timeout after 600 seconds",
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='masscan_sweep',
                stdout="",
                stderr=str(e),
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )


class FfufExecutor:
    """Executor for ffuf web fuzzing"""
    
    @staticmethod
    def execute(params: Dict[str, Any], scope_validator: ScopeValidator) -> ToolCallResponse:
        """Execute ffuf fuzzing"""
        start_time = datetime.now()
        
        url = params.get('url')
        wordlist = params.get('wordlist', '/usr/share/wordlists/dirb/common.txt')
        extensions = params.get('extensions', 'txt,html,php,asp,aspx,jsp')
        method = params.get('method', 'GET')
        
        # Validate URL target
        from urllib.parse import urlparse
        parsed = urlparse(url)
        if not scope_validator.validate_ip(parsed.hostname):
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='ffuf_fuzz',
                stdout="",
                stderr=f"Host {parsed.hostname} is outside allowed scope",
                return_code=403,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        
        # Build command
        output_file = f"/tmp/scans/ffuf_{parsed.hostname}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        cmd = [
            'ffuf',
            '-u', f'{url}/FUZZ',
            '-w', wordlist,
            '-x', extensions,
            '-X', method,
            '-o', output_file,
            '-of', 'json'
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Parse output
            parsed_output = None
            if Path(output_file).exists():
                with open(output_file, 'r') as f:
                    parsed_output = json.load(f)
            
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=result.returncode == 0,
                tool='ffuf_fuzz',
                stdout=result.stdout,
                stderr=result.stderr,
                return_code=result.returncode,
                execution_time=(datetime.now() - start_time).total_seconds(),
                parsed_output=parsed_output,
                timestamp=datetime.now().isoformat()
            )
        except subprocess.TimeoutExpired:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='ffuf_fuzz',
                stdout="",
                stderr="Fuzzing timeout after 300 seconds",
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            return ToolCallResponse(
                request_id=params.get('request_id'),
                success=False,
                tool='ffuf_fuzz',
                stdout="",
                stderr=str(e),
                return_code=-1,
                execution_time=(datetime.now() - start_time).total_seconds(),
                timestamp=datetime.now().isoformat()
            )


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

def create_app(scope_file: str) -> FastAPI:
    """Create FastAPI application with MCP server"""
    
    scope_path = Path(scope_file)
    scope_validator = ScopeValidator(scope_path)
    tool_registry = ToolRegistry(scope_validator)
    
    app = FastAPI(
        title="Project Aegis MCP Server",
        description="Model Context Protocol Server for AI-driven Penetration Testing",
        version="1.0.0"
    )
    
    @app.on_startup
    async def startup_event():
        """Initialize on startup"""
        logger.info("Project Aegis MCP Server starting up...")
        logger.info(f"Scope file: {scope_file}")
        logger.info(f"Available tools: {len(tool_registry.list_tools())}")
    
    @app.get("/")
    async def root():
        """Root endpoint"""
        return {
            "service": "Project Aegis MCP Server",
            "version": "1.0.0",
            "status": "running",
            "tools_available": len(tool_registry.list_tools())
        }
    
    @app.get("/mcp/discovery")
    async def discover_tools():
        """MCP Discovery endpoint - returns available tools"""
        tools = []
        for tool_def in tool_registry.list_tools():
            tools.append({
                'name': tool_def.name,
                'description': tool_def.description,
                'parameters': tool_def.parameters,
                'tool_type': tool_def.tool_type.value,
                'requires_root': tool_def.requires_root
            })
        
        return {
            'mcp_version': '1.0.0',
            'tools': tools,
            'scope_rules': asdict(scope_validator.scope_rules)
        }
    
    @app.post("/mcp/execute")
    async def execute_tool(request: ToolCallRequest):
        """Execute a tool with given parameters"""
        
        # Validate tool exists
        tool_def = tool_registry.get_tool(request.tool)
        if not tool_def:
            raise HTTPException(
                status_code=404,
                detail=f"Tool '{request.tool}' not found"
            )
        
        # Validate attack type
        if not scope_validator.validate_attack_type(tool_def.tool_type.value):
            raise HTTPException(
                status_code=403,
                detail=f"Attack type '{tool_def.tool_type.value}' not allowed by scope"
            )
        
        logger.info(f"Executing tool: {request.tool} with params: {request.parameters}")
        
        # Execute tool
        if request.tool == 'nmap_scan':
            response = NmapExecutor.execute(request.parameters, scope_validator)
        elif request.tool == 'masscan_sweep':
            response = MasscanExecutor.execute(request.parameters, scope_validator)
        elif request.tool == 'ffuf_fuzz':
            response = FfufExecutor.execute(request.parameters, scope_validator)
        else:
            raise HTTPException(
                status_code=501,
                detail=f"Tool '{request.tool}' not yet implemented"
            )
        
        logger.info(f"Tool execution completed: {response.success}")
        return response
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "system_resources": {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent
            }
        }
    
    return app


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Project Aegis MCP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8080, help="Port to bind to")
    parser.add_argument("--scope-file", required=True, help="Path to scope.json file")
    
    args = parser.parse_args()
    
    # Create and run app
    app = create_app(args.scope_file)
    
    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")