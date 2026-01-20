/*
Project Aegis - Neo4j Knowledge Graph Initialization
Creates the graph schema for CPS penetration testing
*/

// Create constraints and indexes for performance
CREATE CONSTRAINT asset_ip_unique IF NOT EXISTS
FOR (a:Asset) REQUIRE a.ip IS UNIQUE;

CREATE CONSTRAINT service_id_unique IF NOT EXISTS
FOR (s:Service) REQUIRE s.id IS UNIQUE;

CREATE CONSTRAINT vuln_cve_unique IF NOT EXISTS
FOR (v:Vulnerability) REQUIRE v.cve_id IS UNIQUE;

CREATE CONSTRAINT identity_username_unique IF NOT EXISTS
FOR (i:Identity) REQUIRE i.username IS UNIQUE;

CREATE CONSTRAINT control_id_unique IF NOT EXISTS
FOR (c:Control) REQUIRE c.id IS UNIQUE;

// Create indexes for faster queries
CREATE INDEX asset_hostname_idx IF NOT EXISTS
FOR (a:Asset) ON (a.hostname);

CREATE INDEX asset_os_idx IF NOT EXISTS
FOR (a:Asset) ON (a.os);

CREATE INDEX service_port_idx IF NOT EXISTS
FOR (s:Service) ON (s.port);

CREATE INDEX service_name_idx IF NOT EXISTS
FOR (s:Service) ON (s.name);

CREATE INDEX vuln_cvss_idx IF NOT EXISTS
FOR (v:Vulnerability) ON (v.cvss_score);

CREATE INDEX vuln_severity_idx IF NOT EXISTS
FOR (v:Vulnerability) ON (v.severity);

CREATE INDEX identity_role_idx IF NOT EXISTS
FOR (i:Identity) ON (i.role);

CREATE INDEX control_type_idx IF NOT EXISTS
FOR (c:Control) ON (c.type);

// Create full-text search indexes
CREATE FULLTEXT INDEX asset_fulltext IF NOT EXISTS
FOR (a:Asset) ON EACH [a.ip, a.hostname, a.os, a.description];

CREATE FULLTEXT INDEX service_fulltext IF NOT EXISTS
FOR (s:Service) ON EACH [s.name, s.version, s.banner];

CREATE FULLTEXT INDEX vuln_fulltext IF NOT EXISTS
FOR (v:Vulnerability) ON EACH [v.cve_id, v.description, v.title];

// Create initial asset categories
MERGE (cat:AssetCategory {name: "Critical Asset"})
SET cat.description = "Systems critical to business operations"
SET cat.priority = 1;

MERGE (cat:AssetCategory {name: "High Value Asset"})
SET cat.description = "Systems with high business value"
SET cat.priority = 2;

MERGE (cat:AssetCategory {name: "Standard Asset"})
SET cat.description = "Regular business systems"
SET cat.priority = 3;

MERGE (cat:AssetCategory {name: "Test Asset"})
SET cat.description = "Non-production test systems"
SET cat.priority = 4;

// Create service categories
MERGE (cat:ServiceCategory {name: "Web Service"})
SET cat.description = "HTTP/HTTPS services"
SET cat.default_ports = [80, 443, 8080, 8443];

MERGE (cat:ServiceCategory {name: "Database Service"})
SET cat.description = "Database management systems"
SET cat.default_ports = [1433, 3306, 5432, 27017];

MERGE (cat:ServiceCategory {name: "Remote Access"})
SET cat.description = "Remote administration services"
SET cat.default_ports = [22, 23, 3389, 5900];

MERGE (cat:ServiceCategory {name: "File Service"})
SET cat.description = "File transfer and sharing services"
SET cat.default_ports = [21, 20, 445, 139];

MERGE (cat:ServiceCategory {name: "Mail Service"})
SET cat.description = "Email related services"
SET cat.default_ports = [25, 110, 143, 993, 995];

MERGE (cat:ServiceCategory {name: "Network Service"})
SET cat.description = "Network infrastructure services"
SET cat.default_ports = [53, 67, 68, 161];

// Create vulnerability severities
MERGE (sev:VulnerabilitySeverity {level: "Critical"})
SET sev.cvss_range = "9.0-10.0"
SET sev.description = "Critical vulnerabilities requiring immediate attention";

MERGE (sev:VulnerabilitySeverity {level: "High"})
SET sev.cvss_range = "7.0-8.9"
SET sev.description = "High severity vulnerabilities";

MERGE (sev:VulnerabilitySeverity {level: "Medium"})
SET sev.cvss_range = "4.0-6.9"
SET sev.description = "Medium severity vulnerabilities";

MERGE (sev:VulnerabilitySeverity {level: "Low"})
SET sev.cvss_range = "0.1-3.9"
SET sev.description = "Low severity vulnerabilities";

MERGE (sev:VulnerabilitySeverity {level: "Info"})
SET sev.cvss_range = "0.0"
SET sev.description = "Informational findings";

// Create control types
MERGE (ct:ControlType {name: "Firewall"})
SET ct.description = "Network traffic filtering system";

MERGE (ct:ControlType {name: "WAF"})
SET ct.description = "Web Application Firewall";

MERGE (ct:ControlType {name: "IDS"})
SET ct.description = "Intrusion Detection System";

MERGE (ct:ControlType {name: "IPS"})
SET ct.description = "Intrusion Prevention System";

MERGE (ct:ControlType {name: "Antivirus"})
SET ct.description = "Malware detection and prevention";

MERGE (ct:ControlType {name: "SIEM"})
SET ct.description = "Security Information and Event Management";

MERGE (ct:ControlType {name: "Access Control"})
SET ct.description = "Access control mechanisms";

// Create relationship types
MERGE (rt:RelationshipType {name: "CONNECTS_TO"})
SET rt.description = "Network connectivity between assets";

MERGE (rt:RelationshipType {name: "HOSTS"})
SET rt.description = "Asset hosts a service";

MERGE (rt:RelationshipType {name: "EXPOSES"})
SET rt.description = "Service exposes a vulnerability";

MERGE (rt:RelationshipType {name: "RUNS_ON"})
SET rt.description = "Service runs on asset";

MERGE (rt:RelationshipType {name: "AFFECTS"})
SET rt.description = "Vulnerability affects service";

MERGE (rt:RelationshipType {name: "MITIGATED_BY"})
SET rt.description = "Vulnerability is mitigated by control";

MERGE (rt:RelationshipType {name: "PROTECTS"})
SET rt.description = "Control protects asset";

MERGE (rt:RelationshipType {name: "HAS_ACCESS_TO"})
SET rt.description = "Identity has access to asset";

MERGE (rt:RelationshipType {name: "AUTHENTICATES_TO"})
SET rt.description = "Identity authenticates to service";

MERGE (rt:RelationshipType {name: "DEPENDS_ON"})
SET rt.description = "Service depends on another service";

MERGE (rt:RelationshipType {name: "PART_OF"})
SET rt.description = "Asset is part of network segment";

// Create sample network topology for demonstration
MERGE (network:Network {name: "DMZ", cidr: "10.0.1.0/24"})
SET network.description = "Demilitarized Zone - External facing services";

MERGE (network:Network {name: "Internal", cidr: "10.0.2.0/24"})
SET network.description = "Internal corporate network";

MERGE (network:Network {name: "Management", cidr: "192.168.1.0/24"})
SET network.description = "Management network for administrators";

// Create pathfinding metadata
MERGE (meta:GraphMetadata {key: "schema_version"})
SET meta.value = "1.0.0"
SET meta.created_at = datetime();

MERGE (meta:GraphMetadata {key: "last_updated"})
SET meta.value = datetime()
SET meta.updated_by = "Aegis Initialization Script";

MERGE (meta:GraphMetadata {key: "purpose"})
SET meta.value = "Cyber-Physical Systems Penetration Testing Knowledge Graph";

// Create graph analytics procedures
CALL gds.graph.create(
    'aegis-graph',
    ['Asset', 'Service', 'Vulnerability', 'Control', 'Identity'],
    ['CONNECTS_TO', 'HOSTS', 'EXPOSES', 'RUNS_ON', 'AFFECTS', 'MITIGATED_BY', 'PROTECTS', 'HAS_ACCESS_TO', 'AUTHENTICATES_TO']
) YIELD graphName AS graph, nodeProjection AS nodes, relationshipProjection AS rels;

// Install APOC procedures for advanced analytics
CALL apoc.periodic.iterate(
    'MATCH (n) RETURN n',
    'SET n.last_analyzed = datetime()',
    {batchSize: 1000}
) YIELD batches, total RETURN batches, total;

// Print completion message
RETURN "Project Aegis Neo4j Graph Schema Initialized Successfully" as message;