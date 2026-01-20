#!/usr/bin/env python3
"""
Project Aegis - OWASP Penetration Test Reporting Standard (OPTRS) Generator
Implements OPTRS v2.0 JSON schema for standardized penetration testing reports
"""

import json
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict, field
from pathlib import Path


# ============================================================================
# OPTRS ENUMS
# ============================================================================

class SeverityLevel(str, Enum):
    """OPTRS severity levels"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFORMATIONAL = "Informational"


class FindingType(str, Enum):
    """Types of security findings"""
    VULNERABILITY = "Vulnerability"
    WEAKNESS = "Weakness"
    INFORMATION = "Information"


class TestingMethod(str, Enum):
    """Methods used for testing"""
    AUTOMATED = "Automated"
    MANUAL = "Manual"
    HYBRID = "Hybrid"


class ToolName(str, Enum):
    """Security testing tools"""
    NMAP = "nmap"
    MASSCAN = "masscan"
    FFUF = "ffuf"
    METASPLOIT = "metasploit"
    GHIDRA = "ghidra"
    CUSTOM = "custom"


class AttackVector(str, Enum):
    """CVSS attack vectors"""
    NETWORK = "Network"
    ADJACENT = "Adjacent"
    LOCAL = "Local"
    PHYSICAL = "Physical"


class AttackComplexity(str, Enum):
    """CVSS attack complexity"""
    LOW = "Low"
    HIGH = "High"


class PrivilegesRequired(str, Enum):
    """CVSS privileges required"""
    NONE = "None"
    LOW = "Low"
    HIGH = "High"


class UserInteraction(str, Enum):
    """CVSS user interaction"""
    NONE = "None"
    REQUIRED = "Required"


class Scope(str, Enum):
    """CVSS scope"""
    UNCHANGED = "Unchanged"
    CHANGED = "Changed"


class ImpactLevel(str, Enum):
    """CVSS impact levels"""
    HIGH = "High"
    LOW = "Low"
    NONE = "None"


# ============================================================================
# OPTRS DATA CLASSES
# ============================================================================

@dataclass
class CVSSVector:
    """CVSS v3.1 vector components"""
    attack_vector: AttackVector
    attack_complexity: AttackComplexity
    privileges_required: PrivilegesRequired
    user_interaction: UserInteraction
    scope: Scope
    confidentiality_impact: ImpactLevel
    integrity_impact: ImpactLevel
    availability_impact: ImpactLevel
    
    def to_vector_string(self) -> str:
        """Convert to CVSS vector string"""
        return (
            f"CVSS:3.1/AV:{self.attack_vector.value[0]}/"
            f"AC:{self.attack_complexity.value[0]}/"
            f"PR:{self.privileges_required.value[0]}/"
            f"UI:{self.user_interaction.value[0]}/"
            f"S:{self.scope.value[0]}/"
            f"C:{self.confidentiality_impact.value[0]}/"
            f"I:{self.integrity_impact.value[0]}/"
            f"A:{self.availability_impact.value[0]}"
        )


@dataclass
class Evidence:
    """Evidence supporting a finding"""
    type: str  # "screenshot", "log", "request", "response", "file"
    data: str  # Base64 encoded or string data
    description: str
    timestamp: datetime
    tool: Optional[ToolName] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RemediationStep:
    """Individual remediation step"""
    step_number: int
    description: str
    command: Optional[str] = None
    expected_result: Optional[str] = None


@dataclass
class Remediation:
    """Remediation information"""
    description: str
    steps: List[RemediationStep]
    references: List[str] = field(default_factory=list)
    tools: List[str] = field(default_factory=list)


@dataclass
class Finding:
    """OPTRS Finding data class"""
    finding_id: str
    title: str
    description: str
    severity: SeverityLevel
    cvss_vector: CVSSVector
    cvss_score: float
    finding_type: FindingType
    cwe_ids: List[str] = field(default_factory=list)
    cve_ids: List[str] = field(default_factory=list)
    evidence: List[Evidence] = field(default_factory=list)
    remediation: Optional[Remediation] = None
    affected_assets: List[str] = field(default_factory=list)
    testing_method: TestingMethod = TestingMethod.AUTOMATED
    tools_used: List[ToolName] = field(default_factory=list)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    discovery_phase: str = ""
    confidence: int = 100
    false_positive: bool = False
    duplicate: bool = False
    tags: List[str] = field(default_factory=list)


@dataclass
class EngagementMetadata:
    """Engagement metadata"""
    engagement_id: str
    name: str
    client_name: str
    start_date: datetime
    end_date: datetime
    tester_name: str
    tester_email: str
    tester_organization: str
    scope_description: str
    methodology: str
    tools_used: List[ToolName]
    compliance_frameworks: List[str] = field(default_factory=list)


@dataclass
class AssetInventory:
    """Asset inventory information"""
    ip_address: str
    hostname: Optional[str] = None
    operating_system: Optional[str] = None
    services: List[Dict[str, Any]] = field(default_factory=list)
    open_ports: List[int] = field(default_factory=list)
    criticality: str = "Unknown"


@dataclass
class OPTRSReport:
    """Complete OPTRS report structure"""
    schema_version: str = "2.0.0"
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    engagement_metadata: EngagementMetadata
    executive_summary: str = ""
    scope: str = ""
    methodology: str = ""
    findings: List[Finding] = field(default_factory=list)
    asset_inventory: List[AssetInventory] = field(default_factory=list)
    risk_summary: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    appendices: Dict[str, Any] = field(default_factory=dict)
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# ============================================================================
# OPTRS GENERATOR CLASS
# ============================================================================

class OPTRSGenerator:
    """Generates OPTRS-compliant reports from Aegis findings"""
    
    def __init__(self, engagement_metadata: EngagementMetadata):
        self.engagement_metadata = engagement_metadata
        self.report = OPTRSReport(engagement_metadata=engagement_metadata)
    
    def add_finding(self, finding: Finding) -> None:
        """Add a finding to the report"""
        self.report.findings.append(finding)
        self._update_risk_summary()
    
    def create_finding_from_action(
        self,
        action_record: Dict[str, Any],
        vulnerability_data: Optional[Dict[str, Any]] = None
    ) -> Finding:
        """Create an OPTRS finding from an action record"""
        
        # Extract basic information
        tool_used = ToolName(action_record.get('tool_executed', 'custom'))
        target = action_record.get('target', 'unknown')
        timestamp = datetime.fromisoformat(action_record.get('execution', {}).get('timestamp', datetime.now(timezone.utc).isostring()))
        
        # Parse results for vulnerability information
        parsed_results = action_record.get('parsed_results', {})
        
        # Create evidence from execution
        evidence = []
        if action_record.get('execution', {}).get('stdout'):
            evidence.append(Evidence(
                type="log",
                data=action_record['execution']['stdout'],
                description=f"Output from {tool_used.value}",
                timestamp=timestamp,
                tool=tool_used
            ))
        
        # Determine severity and CVSS based on findings
        cvss_vector = CVSSVector(
            attack_vector=AttackVector.NETWORK,
            attack_complexity=AttackComplexity.LOW,
            privileges_required=PrivilegesRequired.NONE,
            user_interaction=UserInteraction.NONE,
            scope=Scope.UNCHANGED,
            confidentiality_impact=ImpactLevel.NONE,
            integrity_impact=ImpactLevel.NONE,
            availability_impact=ImpactLevel.NONE
        )
        
        cvss_score = 0.0
        severity = SeverityLevel.INFORMATIONAL
        
        # Update based on vulnerability data
        if vulnerability_data:
            if vulnerability_data.get('severity'):
                severity = SeverityLevel(vulnerability_data['severity'])
            
            if vulnerability_data.get('cvss_score'):
                cvss_score = vulnerability_data['cvss_score']
                
                # Map CVSS score to qualitative severity
                if cvss_score >= 9.0:
                    severity = SeverityLevel.CRITICAL
                elif cvss_score >= 7.0:
                    severity = SeverityLevel.HIGH
                elif cvss_score >= 4.0:
                    severity = SeverityLevel.MEDIUM
                elif cvss_score > 0:
                    severity = SeverityLevel.LOW
        
        # Create finding
        finding = Finding(
            finding_id=f"finding-{action_record.get('action_id', str(uuid.uuid4()))}",
            title=f"{tool_used.value.upper()} Scan Results - {target}",
            description=self._generate_finding_description(action_record, vulnerability_data),
            severity=severity,
            cvss_vector=cvss_vector,
            cvss_score=cvss_score,
            finding_type=FindingType.INFORMATION,
            evidence=evidence,
            affected_assets=[target],
            tools_used=[tool_used],
            timestamp=timestamp,
            discovery_phase=action_record.get('metadata', {}).get('hypothesis', 'Discovery'),
            tags=[tool_used.value, target]
        )
        
        return finding
    
    def _generate_finding_description(
        self,
        action_record: Dict[str, Any],
        vulnerability_data: Optional[Dict[str, Any]]
    ) -> str:
        """Generate a detailed finding description"""
        
        description_parts = []
        
        # Tool and target information
        tool = action_record.get('tool_executed', 'unknown')
        target = action_record.get('target', 'unknown')
        
        description_parts.append(f"Automated security assessment using {tool} against {target}.")
        
        # Add hypothesis if available
        if action_record.get('metadata', {}).get('hypothesis'):
            description_parts.append(f"\nHypothesis: {action_record['metadata']['hypothesis']}")
        
        # Add parsed results
        parsed = action_record.get('parsed_results', {})
        if parsed:
            if parsed.get('hosts'):
                host_count = len(parsed['hosts'])
                description_parts.append(f"\nDiscovered {host_count} active host(s).")
                
                for host in parsed['hosts'][:3]:  # Limit to first 3 hosts
                    if host.get('ports'):
                        open_ports = [p for p in host.get('ports', []) if p.get('state') == 'open']
                        description_parts.append(
                            f"\n- {host.get('address', 'unknown')}: {len(open_ports)} open port(s)"
                        )
        
        # Add vulnerability data
        if vulnerability_data:
            if vulnerability_data.get('description'):
                description_parts.append(f"\nVulnerability Details: {vulnerability_data['description']}")
        
        # Add execution summary
        execution = action_record.get('execution', {})
        if execution.get('execution_time'):
            description_parts.append(
                f"\nExecution completed in {execution['execution_time']:.2f} seconds."
            )
        
        return ' '.join(description_parts)
    
    def _update_risk_summary(self) -> None:
        """Update the risk summary based on current findings"""
        
        severity_counts = {
            SeverityLevel.CRITICAL: 0,
            SeverityLevel.HIGH: 0,
            SeverityLevel.MEDIUM: 0,
            SeverityLevel.LOW: 0,
            SeverityLevel.INFORMATIONAL: 0
        }
        
        total_cvss = 0.0
        
        for finding in self.report.findings:
            severity_counts[finding.severity] += 1
            total_cvss += finding.cvss_score
        
        total_findings = len(self.report.findings)
        avg_cvss = total_cvss / total_findings if total_findings > 0 else 0.0
        
        self.report.risk_summary = {
            "total_findings": total_findings,
            "severity_distribution": {
                level.value: count for level, count in severity_counts.items()
            },
            "average_cvss_score": round(avg_cvss, 2),
            "risk_level": self._calculate_risk_level(severity_counts),
            "critical_findings": severity_counts[SeverityLevel.CRITICAL],
            "high_findings": severity_counts[SeverityLevel.HIGH],
            "medium_findings": severity_counts[SeverityLevel.MEDIUM],
            "low_findings": severity_counts[SeverityLevel.LOW],
            "informational_findings": severity_counts[SeverityLevel.INFORMATIONAL]
        }
    
    def _calculate_risk_level(self, severity_counts: Dict[SeverityLevel, int]) -> str:
        """Calculate overall risk level"""
        
        if severity_counts[SeverityLevel.CRITICAL] > 0:
            return "Critical"
        elif severity_counts[SeverityLevel.HIGH] > 0:
            return "High"
        elif severity_counts[SeverityLevel.MEDIUM] > 2:
            return "Medium-High"
        elif severity_counts[SeverityLevel.MEDIUM] > 0:
            return "Medium"
        else:
            return "Low"
    
    def create_remediation_for_finding(self, finding: Finding) -> Remediation:
        """Generate remediation steps for a finding"""
        
        steps = []
        
        # Generic remediation based on severity
        if finding.cvss_score >= 9.0:
            steps = [
                RemediationStep(
                    step_number=1,
                    description="Immediately isolate affected systems",
                    expected_result="Systems are isolated from network"
                ),
                RemediationStep(
                    step_number=2,
                    description="Apply vendor security patches",
                    expected_result="Patches are successfully applied"
                ),
                RemediationStep(
                    step_number=3,
                    description="Verify remediation through testing",
                    expected_result="Vulnerability is confirmed resolved"
                )
            ]
        elif finding.cvss_score >= 7.0:
            steps = [
                RemediationStep(
                    step_number=1,
                    description="Review and apply security patches",
                    expected_result="Latest patches are installed"
                ),
                RemediationStep(
                    step_number=2,
                    description="Implement compensating controls",
                    expected_result="Additional security controls are in place"
                )
            ]
        else:
            steps = [
                RemediationStep(
                    step_number=1,
                    description="Schedule patch deployment",
                    expected_result="Patch deployment is scheduled"
                )
            ]
        
        # Tool-specific remediation
        if ToolName.NMAP in finding.tools_used:
            steps.insert(0, RemediationStep(
                step_number=1,
                description="Review network exposure and close unnecessary ports",
                expected_result="Attack surface is reduced"
            ))
        
        return Remediation(
            description=f"Remediation steps for {finding.title}",
            steps=steps,
            references=[
                "https://owasp.org/www-project-top-ten/",
                "https://www.cisecurity.org/controls/"
            ],
            tools=["patch_management", "vulnerability_scanner"]
        )
    
    def generate_report_json(self) -> Dict[str, Any]:
        """Generate the complete OPTRS report as JSON"""
        
        # Add remediations to findings
        for finding in self.report.findings:
            if finding.remediation is None:
                finding.remediation = self.create_remediation_for_finding(finding)
        
        # Update recommendations
        self.report.recommendations = self._generate_recommendations()
        
        # Convert to JSON-serializable dict
        report_dict = asdict(self.report)
        
        # Convert datetime objects to ISO strings
        def convert_datetime(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            elif isinstance(obj, dict):
                return {k: convert_datetime(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_datetime(item) for item in obj]
            else:
                return obj
        
        return convert_datetime(report_dict)
    
    def _generate_recommendations(self) -> List[str]:
        """Generate overall recommendations"""
        
        recommendations = []
        
        # Based on risk summary
        if self.report.risk_summary.get('critical_findings', 0) > 0:
            recommendations.append(
                "Critical vulnerabilities detected. Immediate remediation required."
            )
        
        if self.report.risk_summary.get('high_findings', 0) > 0:
            recommendations.append(
                "High-severity findings present. Prioritize remediation efforts."
            )
        
        # General recommendations
        recommendations.extend([
            "Implement regular vulnerability scanning and patch management.",
            "Review network segmentation and access controls.",
            "Conduct security awareness training for staff.",
            "Establish continuous security monitoring."
        ])
        
        return recommendations
    
    def save_report(self, filepath: Union[str, Path]) -> bool:
        """Save the OPTRS report to a JSON file"""
        
        try:
            report_json = self.generate_report_json()
            
            with open(filepath, 'w') as f:
                json.dump(report_json, f, indent=2)
            
            logger.info(f"OPTRS report saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save OPTRS report: {e}")
            return False


# ============================================================================
# REPORTING INTEGRATION
# ============================================================================

class ReportIntegrator:
    """Integrates with external systems for reporting"""
    
    def __init__(self, optrs_generator: OPTRSGenerator):
        self.optrs_generator = optrs_generator
    
    def generate_jira_issues(self, findings: List[Finding]) -> List[Dict[str, Any]]:
        """Generate Jira issue data from findings"""
        
        issues = []
        
        for finding in findings:
            issue = {
                "fields": {
                    "project": {"key": "SEC"},
                    "summary": f"[{finding.severity.value}] {finding.title}",
                    "description": finding.description,
                    "issuetype": {"name": "Security Vulnerability"},
                    "priority": {
                        "name": self._map_severity_to_jira_priority(finding.severity)
                    },
                    "labels": ["aegis", "automated", finding.severity.value.lower()],
                    "customfield_10001": finding.cvss_score,  # CVSS Score field
                    "customfield_10002": finding.cvss_vector.to_vector_string(),  # CVSS Vector field
                }
            }
            
            # Add remediation steps if available
            if finding.remediation:
                remediation_text = "\n".join([
                    f"Step {step.step_number}: {step.description}"
                    for step in finding.remediation.steps
                ])
                issue["fields"]["customfield_10003"] = remediation_text
            
            issues.append(issue)
        
        return issues
    
    def generate_notion_blocks(self, report: OPTRSReport) -> List[Dict[str, Any]]:
        """Generate Notion blocks for dashboard"""
        
        blocks = [
            {
                "object": "block",
                "type": "heading_1",
                "heading_1": {
                    "rich_text": [{"type": "text", "text": {"content": "Project Aegis Security Assessment"}}]
                }
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"Engagement: {report.engagement_metadata.name}"}}
                    ]
                }
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"Client: {report.engagement_metadata.client_name}"}}
                    ]
                }
            }
        ]
        
        # Add risk summary
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "Risk Summary"}}]
            }
        })
        
        risk_summary = report.risk_summary
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": f"Total Findings: {risk_summary.get('total_findings', 0)}"}}]
            }
        })
        
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": f"Critical: {risk_summary.get('critical_findings', 0)}"}}]
            }
        })
        
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": f"High: {risk_summary.get('high_findings', 0)}"}}]
            }
        })
        
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": f"Medium: {risk_summary.get('medium_findings', 0)}"}}]
            }
        })
        
        # Add findings table
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "Findings"}}]
            }
        })
        
        for finding in report.findings[:10]:  # Limit to first 10 findings
            blocks.append({
                "object": "block",
                "type": "heading_3",
                "heading_3": {
                    "rich_text": [{"type": "text", "text": {"content": f"[{finding.severity.value}] {finding.title}"}}]
                }
            })
            
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"type": "text", "text": {"content": finding.description[:500] + "..." if len(finding.description) > 500 else finding.description}}]
                }
            })
        
        return blocks
    
    def _map_severity_to_jira_priority(self, severity: SeverityLevel) -> str:
        """Map OPTRS severity to Jira priority"""
        mapping = {
            SeverityLevel.CRITICAL: "Critical",
            SeverityLevel.HIGH: "High",
            SeverityLevel.MEDIUM: "Medium",
            SeverityLevel.LOW: "Low",
            SeverityLevel.INFORMATIONAL: "Lowest"
        }
        return mapping.get(severity, "Medium")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

logger = logging.getLogger(__name__)

def main():
    """Example usage of OPTRS generator"""
    
    # Create engagement metadata
    engagement = EngagementMetadata(
        engagement_id="aegis-engagement-001",
        name="Sample CPS Penetration Test",
        client_name="Sample Organization",
        start_date=datetime.now(timezone.utc),
        end_date=datetime.now(timezone.utc),
        tester_name="Aegis AI Agent",
        tester_email="aegis@security.local",
        tester_organization="Project Aegis",
        scope_description="Authorized penetration testing of CPS infrastructure",
        methodology="Neuro-Symbolic AI with OODA loop",
        tools_used=[ToolName.NMAP, ToolName.FFUF]
    )
    
    # Create report generator
    generator = OPTRSGenerator(engagement)
    
    # Create sample finding
    cvss_vector = CVSSVector(
        attack_vector=AttackVector.NETWORK,
        attack_complexity=AttackComplexity.LOW,
        privileges_required=PrivilegesRequired.NONE,
        user_interaction=UserInteraction.NONE,
        scope=Scope.UNCHANGED,
        confidentiality_impact=ImpactLevel.LOW,
        integrity_impact=ImpactLevel.NONE,
        availability_impact=ImpactLevel.NONE
    )
    
    finding = Finding(
        finding_id="finding-sample-001",
        title="Open SSH Service Detected",
        description="SSH service is running on port 22 and allows remote access",
        severity=SeverityLevel.MEDIUM,
        cvss_vector=cvss_vector,
        cvss_score=5.3,
        finding_type=FindingType.INFORMATION,
        affected_assets=["192.168.1.100"],
        tools_used=[ToolName.NMAP],
        tags=["ssh", "remote-access", "network-service"]
    )
    
    generator.add_finding(finding)
    
    # Generate and save report
    report_json = generator.generate_report_json()
    print(json.dumps(report_json, indent=2))


if __name__ == "__main__":
    main()