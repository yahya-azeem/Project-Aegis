#!/usr/bin/env python3
"""
Project Aegis - Qdrant Vector Database Population Script
Populates vector collections with CVE knowledge, technical manuals, and exploit patterns
"""

import json
import logging
import requests
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import xml.etree.ElementTree as ET

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Qdrant configuration
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
QDRANT_URL = f"http://{QDRANT_HOST}:{QDRANT_PORT}"

def create_collection(collection_name: str, vector_size: int = 384) -> bool:
    """Create a Qdrant collection"""
    try:
        response = requests.put(
            f"{QDRANT_URL}/collections/{collection_name}",
            json={
                "vectors": {
                    "size": vector_size,
                    "distance": "Cosine"
                },
                "optimizers_config": {
                    "default_segment_number": 2
                }
            }
        )
        
        if response.status_code in [200, 201]:
            logger.info(f"Collection '{collection_name}' created successfully")
            return True
        elif response.status_code == 409:
            logger.info(f"Collection '{collection_name}' already exists")
            return True
        else:
            logger.error(f"Failed to create collection '{collection_name}': {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error creating collection '{collection_name}': {e}")
        return False

def generate_embedding(text: str, vector_size: int = 384) -> List[float]:
    """Generate a simple embedding from text (placeholder implementation)"""
    # In production, use a proper embedding model like sentence-transformers
    # This is a simplified placeholder that generates consistent vectors
    
    # Simple hash-based embedding for demonstration
    import hashlib
    embedding = []
    
    for i in range(vector_size):
        # Generate deterministic float from text and dimension index
        hash_input = f"{text}_{i}"
        hash_bytes = hashlib.md5(hash_input.encode()).digest()
        # Convert to float between -1 and 1
        float_val = (int.from_bytes(hash_bytes[:4], 'big') / (2**32 - 1)) * 2 - 1
        embedding.append(float_val)
    
    return embedding

def populate_cve_knowledge_base() -> bool:
    """Populate CVE knowledge base collection"""
    collection_name = "cve_knowledge_base"
    
    if not create_collection(collection_name):
        return False
    
    # Sample CVE data - in production, load from NVD database
    sample_cves = [
        {
            "cve_id": "CVE-2021-44228",
            "title": "Apache Log4j2 JNDI features do not protect against attacker controlled LDAP",
            "description": "Apache Log4j2 2.0-beta9 through 2.15.0 (excluding security releases 2.12.2, 2.12.3, and 2.3.1) JNDI features used in configuration, log messages, and parameters do not protect against attacker controlled LDAP and other JNDI related endpoints.",
            "cvss_score": 10.0,
            "severity": "Critical",
            "attack_vector": "Network",
            "attack_complexity": "Low",
            "privileges_required": "None",
            "user_interaction": "None",
            "scope": "Changed",
            "confidentiality_impact": "High",
            "integrity_impact": "High",
            "availability_impact": "High",
            "exploit_available": True,
            "exploit_ease": "Easy",
            "affected_products": ["Apache Log4j2 2.0-beta9", "Apache Log4j2 2.15.0"],
            "references": [
                "https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
                "https://logging.apache.org/log4j/2.x/security.html"
            ]
        },
        {
            "cve_id": "CVE-2020-1472",
            "title": "Microsoft Netlogon Elevation of Privilege Vulnerability",
            "description": "An elevation of privilege vulnerability exists when an attacker establishes a vulnerable Netlogon secure channel connection to a domain controller, using the Netlogon Remote Protocol (MS-NRPC).",
            "cvss_score": 10.0,
            "severity": "Critical",
            "attack_vector": "Network",
            "attack_complexity": "Low",
            "privileges_required": "None",
            "user_interaction": "None",
            "scope": "Changed",
            "confidentiality_impact": "High",
            "integrity_impact": "High",
            "availability_impact": "High",
            "exploit_available": True,
            "exploit_ease": "Easy",
            "affected_products": ["Windows Server 2008", "Windows Server 2012", "Windows Server 2016", "Windows Server 2019"],
            "references": [
                "https://nvd.nist.gov/vuln/detail/CVE-2020-1472",
                "https://msrc.microsoft.com/update-guide/vulnerability/CVE-2020-1472"
            ]
        },
        {
            "cve_id": "CVE-2019-19781",
            "title": "Citrix ADC and Gateway Remote Code Execution",
            "description": "Directory traversal vulnerability in Citrix Application Delivery Controller (ADC) and Gateway allows remote code execution.",
            "cvss_score": 9.8,
            "severity": "Critical",
            "attack_vector": "Network",
            "attack_complexity": "Low",
            "privileges_required": "None",
            "user_interaction": "None",
            "scope": "Changed",
            "confidentiality_impact": "High",
            "integrity_impact": "High",
            "availability_impact": "High",
            "exploit_available": True,
            "exploit_ease": "Easy",
            "affected_products": ["Citrix ADC", "Citrix Gateway"],
            "references": [
                "https://nvd.nist.gov/vuln/detail/CVE-2019-19781"
            ]
        },
        {
            "cve_id": "CVE-2021-34527",
            "title": "Windows Print Spooler Elevation of Privilege Vulnerability",
            "description": "The Windows Print Spooler service contains an elevation of privilege vulnerability.",
            "cvss_score": 8.8,
            "severity": "High",
            "attack_vector": "Local",
            "attack_complexity": "Low",
            "privileges_required": "Low",
            "user_interaction": "None",
            "scope": "Changed",
            "confidentiality_impact": "High",
            "integrity_impact": "High",
            "availability_impact": "High",
            "exploit_available": True,
            "exploit_ease": "Medium",
            "affected_products": ["Windows Server 2019", "Windows 10"],
            "references": [
                "https://nvd.nist.gov/vuln/detail/CVE-2021-34527"
            ]
        },
        {
            "cve_id": "CVE-2020-0688",
            "title": "Microsoft Exchange Server Remote Code Execution",
            "description": "A remote code execution vulnerability exists in Microsoft Exchange Server.",
            "cvss_score": 8.8,
            "severity": "High",
            "attack_vector": "Network",
            "attack_complexity": "Low",
            "privileges_required": "None",
            "user_interaction": "None",
            "scope": "Unchanged",
            "confidentiality_impact": "High",
            "integrity_impact": "High",
            "availability_impact": "High",
            "exploit_available": True,
            "exploit_ease": "Easy",
            "affected_products": ["Microsoft Exchange Server 2010", "Microsoft Exchange Server 2013", "Microsoft Exchange Server 2016", "Microsoft Exchange Server 2019"],
            "references": [
                "https://nvd.nist.gov/vuln/detail/CVE-2020-0688"
            ]
        }
    ]
    
    points = []
    for i, cve in enumerate(sample_cves):
        # Generate embedding from CVE description and title
        text = f"{cve['title']} {cve['description']}"
        embedding = generate_embedding(text)
        
        point = {
            "id": i,
            "vector": embedding,
            "payload": cve
        }
        points.append(point)
    
    # Upload points in batches
    batch_size = 100
    total_uploaded = 0
    
    for batch_start in range(0, len(points), batch_size):
        batch = points[batch_start:batch_start + batch_size]
        
        response = requests.put(
            f"{QDRANT_URL}/collections/{collection_name}/points",
            json={"points": batch}
        )
        
        if response.status_code in [200, 201]:
            total_uploaded += len(batch)
            logger.info(f"Uploaded {total_uploaded}/{len(points)} CVE records")
        else:
            logger.error(f"Failed to upload batch: {response.text}")
            return False
    
    logger.info(f"Successfully populated {collection_name} with {total_uploaded} CVE records")
    return True

def populate_technical_manuals() -> bool:
    """Populate technical manuals collection"""
    collection_name = "technical_manuals"
    
    if not create_collection(collection_name):
        return False
    
    # Sample technical documentation
    manuals = [
        {
            "title": "Modbus Protocol Specification",
            "content": "Modbus is a serial communications protocol published by Modicon in 1979 for use with its programmable logic controllers (PLCs). It has become a de facto standard communications protocol in industry, and is now the most commonly available means of connecting industrial electronic devices.",
            "category": "industrial_protocol",
            "protocol": "Modbus",
            "port": 502,
            "vulnerabilities": ["unencrypted_communication", "lack_of_authentication", "replay_attacks"],
            "attack_vectors": ["traffic_interception", "command_injection", "device_spoofing"]
        },
        {
            "title": "DNP3 Protocol Guide",
            "content": "Distributed Network Protocol 3 (DNP3) is a set of communications protocols used between components in process automation systems. Its main use is in utilities such as electric and water companies.",
            "category": "industrial_protocol",
            "protocol": "DNP3",
            "port": 20000,
            "vulnerabilities": ["authentication_weakness", "replay_vulnerability", "denial_of_service"],
            "attack_vectors": ["master_spoofing", "outstation_compromise", "protocol_manipulation"]
        },
        {
            "title": "OPC UA Security Model",
            "content": "OPC Unified Architecture (OPC UA) is a machine-to-machine communication protocol for industrial automation developed by the OPC Foundation. It provides a secure and reliable framework for industrial communication.",
            "category": "industrial_protocol",
            "protocol": "OPC UA",
            "port": 4840,
            "vulnerabilities": ["certificate_management", "session_hijacking", "xml_parsing"],
            "attack_vectors": ["certificate_abuse", "session_compromise", "xml_external_entity"]
        },
        {
            "title": "Siemens S7-300 PLC Manual",
            "content": "The SIMATIC S7-300 is used in many industrial automation applications. Communication is typically done via PROFIBUS or Industrial Ethernet. Security features include access protection and communication encryption.",
            "category": "hardware_manual",
            "manufacturer": "Siemens",
            "model": "S7-300",
            "communication": ["PROFIBUS", "Industrial Ethernet"],
            "vulnerabilities": ["hardcoded_credentials", "protocol_weakness", "firmware_vulnerabilities"],
            "attack_vectors": ["plc_programming_access", "network_intrusion", "firmware_exploitation"]
        },
        {
            "title": "Allen-Bradley ControlLogix Security",
            "content": "ControlLogix systems from Rockwell Automation use EtherNet/IP for communication. Security considerations include controller authentication, firmware integrity, and network segmentation.",
            "category": "hardware_manual",
            "manufacturer": "Rockwell Automation",
            "model": "ControlLogix",
            "communication": ["EtherNet/IP", "ControlNet"],
            "vulnerabilities": ["authentication_bypass", "firmware_issues", "network_exposure"],
            "attack_vectors": ["controller_access", "network_based_attacks", "firmware_manipulation"]
        }
    ]
    
    points = []
    for i, manual in enumerate(manuals):
        # Combine title and content for embedding
        text = f"{manual['title']} {manual['content']}"
        embedding = generate_embedding(text)
        
        point = {
            "id": i,
            "vector": embedding,
            "payload": manual
        }
        points.append(point)
    
    # Upload points
    response = requests.put(
        f"{QDRANT_URL}/collections/{collection_name}/points",
        json={"points": points}
    )
    
    if response.status_code in [200, 201]:
        logger.info(f"Successfully populated {collection_name} with {len(points)} technical manuals")
        return True
    else:
        logger.error(f"Failed to populate {collection_name}: {response.text}")
        return False

def populate_exploit_patterns() -> bool:
    """Populate exploit patterns collection"""
    collection_name = "exploit_patterns"
    
    if not create_collection(collection_name):
        return False
    
    # Common attack patterns and methodologies
    patterns = [
        {
            "pattern_name": "Network Enumeration",
            "description": "Initial network discovery and port scanning to identify attack surface",
            "tools": ["nmap", "masscan", "zmap"],
            "techniques": ["port_scanning", "service_detection", "os_fingerprinting"],
            "indicators": ["open_ports", "service_banners", "network_topology"],
            "next_steps": ["service_enumeration", "vulnerability_scanning"],
            "success_indicators": ["identified_services", "network_map"]
        },
        {
            "pattern_name": "Web Application Discovery",
            "description": "Directory and file enumeration on web servers",
            "tools": ["ffuf", "dirb", "gobuster"],
            "techniques": ["directory_bruteforce", "file_discovery", "subdomain_enumeration"],
            "indicators": ["hidden_directories", "backup_files", "admin_interfaces"],
            "next_steps": ["web_vulnerability_scan", "authentication_bypass"],
            "success_indicators": ["discovered_endpoints", "admin_access"]
        },
        {
            "pattern_name": "Credential Attacks",
            "description": "Attempts to gain access through credential-based attacks",
            "tools": ["hydra", "medusa", "john"],
            "techniques": ["brute_force", "credential_stuffing", "password_spraying"],
            "indicators": ["weak_passwords", "default_credentials", "password_reuse"],
            "next_steps": ["privilege_escalation", "lateral_movement"],
            "success_indicators": ["valid_credentials", "system_access"]
        },
        {
            "pattern_name": "Privilege Escalation",
            "description": "Techniques to gain higher privileges on compromised systems",
            "tools": ["linpeas", "winpeas", "powerup"],
            "techniques": ["suid_abuse", "kernel_exploits", "token_impersonation"],
            "indicators": ["misconfigurations", "vulnerable_services", "weak_permissions"],
            "next_steps": ["persistence", "data_exfiltration"],
            "success_indicators": ["root_access", "system_control"]
        },
        {
            "pattern_name": "Lateral Movement",
            "description": "Moving through the network to reach target systems",
            "tools": ["bloodhound", "crackmapexec", "impacket"],
            "techniques": ["pass_the_hash", "kerberoasting", "network_pivoting"],
            "indicators": ["domain_credentials", "network_shares", "service_accounts"],
            "next_steps": ["target_compromise", "data_collection"],
            "success_indicators": ["domain_admin", "target_access"]
        }
    ]
    
    points = []
    for i, pattern in enumerate(patterns):
        # Combine pattern information for embedding
        text = f"{pattern['pattern_name']} {pattern['description']} {' '.join(pattern['techniques'])}"
        embedding = generate_embedding(text)
        
        point = {
            "id": i,
            "vector": embedding,
            "payload": pattern
        }
        points.append(point)
    
    # Upload points
    response = requests.put(
        f"{QDRANT_URL}/collections/{collection_name}/points",
        json={"points": points}
    )
    
    if response.status_code in [200, 201]:
        logger.info(f"Successfully populated {collection_name} with {len(points)} exploit patterns")
        return True
    else:
        logger.error(f"Failed to populate {collection_name}: {response.text}")
        return False

def main():
    """Main function to populate all collections"""
    logger.info("Starting Qdrant database population for Project Aegis")
    
    # Wait for Qdrant to be ready
    import time
    time.sleep(5)
    
    # Populate collections
    success = True
    
    logger.info("Populating CVE knowledge base...")
    if not populate_cve_knowledge_base():
        success = False
    
    logger.info("Populating technical manuals...")
    if not populate_technical_manuals():
        success = False
    
    logger.info("Populating exploit patterns...")
    if not populate_exploit_patterns():
        success = False
    
    if success:
        logger.info("All Qdrant collections populated successfully")
    else:
        logger.error("Some collections failed to populate")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)