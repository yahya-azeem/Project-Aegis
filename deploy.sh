#!/bin/bash

# Project Aegis Deployment Script
# Automated deployment for the autonomous AI red team pentester

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
AEGIS_VERSION="1.0.0"
DOCKER_COMPOSE_FILE="docker-compose.yml"
ENV_FILE=".env"

# Functions
print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════════════════════╗"
    echo "║                              PROJECT AEGIS                                  ║"
    echo "║                    Autonomous AI Red Team Pentester                         ║"
    echo "║                            Version $AEGIS_VERSION                              ║"
    echo "╚══════════════════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_step() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    print_step "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    
    print_success "All prerequisites satisfied"
}

check_docker_running() {
    print_step "Checking if Docker is running..."
    
    if ! docker info &> /dev/null; then
        print_error "Docker is not running. Please start Docker service."
        exit 1
    fi
    
    print_success "Docker is running"
}

setup_environment() {
    print_step "Setting up environment..."
    
    if [ ! -f "$ENV_FILE" ]; then
        print_step "Creating environment file from template..."
        cp .env.template .env
        print_warning "Please edit .env file with your API keys and configuration"
        print_warning "At minimum, you need to set GEMINI_API_KEY"
    else
        print_success "Environment file already exists"
    fi
    
    # Create necessary directories
    mkdir -p logs
    mkdir -p reports
    mkdir -p data/backups
    mkdir -p data/scans
    
    print_success "Environment setup complete"
}

validate_environment() {
    print_step "Validating environment configuration..."
    
    if [ -f "$ENV_FILE" ]; then
        # Check for required variables
        if ! grep -q "GEMINI_API_KEY=" .env || grep -q "GEMINI_API_KEY=$" .env; then
            print_error "GEMINI_API_KEY is not set in .env file"
            print_error "Please obtain a Google Gemini API key and set it in .env"
            exit 1
        fi
        
        print_success "Environment configuration validated"
    else
        print_error "Environment file not found"
        exit 1
    fi
}

deploy_infrastructure() {
    print_step "Deploying Project Aegis infrastructure..."
    
    # Pull latest images
    print_step "Pulling Docker images..."
    docker-compose -f $DOCKER_COMPOSE_FILE pull
    
    # Start services
    print_step "Starting services..."
    docker-compose -f $DOCKER_COMPOSE_FILE up -d
    
    print_success "Infrastructure deployed"
}

wait_for_services() {
    print_step "Waiting for services to be ready..."
    
    local max_attempts=30
    local attempt=1
    
    # Wait for Redis
    print_step "Waiting for Redis..."
    while ! docker-compose exec -T redis redis-cli -a $(grep REDIS_PASSWORD .env | cut -d'=' -f2) ping &>/dev/null; do
        if [ $attempt -ge $max_attempts ]; then
            print_error "Redis failed to start"
            exit 1
        fi
        echo -n "."
        sleep 2
        ((attempt++))
    done
    print_success "Redis is ready"
    
    # Wait for Neo4j
    print_step "Waiting for Neo4j..."
    attempt=1
    while ! docker-compose exec -T neo4j cypher-shell -u neo4j -p $(grep NEO4J_PASSWORD .env | cut -d'=' -f2) "RETURN 1" &>/dev/null; do
        if [ $attempt -ge $max_attempts ]; then
            print_error "Neo4j failed to start"
            exit 1
        fi
        echo -n "."
        sleep 3
        ((attempt++))
    done
    print_success "Neo4j is ready"
    
    # Wait for Qdrant
    print_step "Waiting for Qdrant..."
    attempt=1
    while ! curl -s http://localhost:6333/healthz &>/dev/null; do
        if [ $attempt -ge $max_attempts ]; then
            print_error "Qdrant failed to start"
            exit 1
        fi
        echo -n "."
        sleep 2
        ((attempt++))
    done
    print_success "Qdrant is ready"
    
    # Wait for n8n
    print_step "Waiting for n8n..."
    attempt=1
    while ! curl -s http://localhost:5678/healthz &>/dev/null; do
        if [ $attempt -ge $max_attempts ]; then
            print_error "n8n failed to start"
            exit 1
        fi
        echo -n "."
        sleep 3
        ((attempt++))
    done
    print_success "n8n is ready"
    
    # Wait for Kali MCP
    print_step "Waiting for Kali MCP Server..."
    attempt=1
    while ! curl -s http://localhost:8080/health &>/dev/null; do
        if [ $attempt -ge $max_attempts ]; then
            print_error "Kali MCP Server failed to start"
            exit 1
        fi
        echo -n "."
        sleep 3
        ((attempt++))
    done
    print_success "Kali MCP Server is ready"
}

initialize_databases() {
    print_step "Initializing databases..."
    
    # Initialize Neo4j schema
    print_step "Initializing Neo4j graph schema..."
    docker-compose exec -T neo4j cypher-shell -u neo4j -p $(grep NEO4J_PASSWORD .env | cut -d'=' -f2) < scripts/neo4j-init.cypher
    print_success "Neo4j schema initialized"
    
    # Populate Qdrant with knowledge base
    print_step "Populating Qdrant vector database..."
    docker-compose exec -T kali-mcp python3 /app/mcp-server/populate-qdrant.py
    print_success "Qdrant populated with knowledge base"
}

show_status() {
    print_step "Checking service status..."
    
    echo -e "\n${BLUE}Service Status:${NC}"
    docker-compose ps
    
    echo -e "\n${BLUE}Access Information:${NC}"
    echo "n8n (Workflow Engine): http://localhost:5678"
    echo "Neo4j (Knowledge Graph): http://localhost:7474"
    echo "Qdrant (Vector DB): http://localhost:6333/dashboard"
    echo "Kali MCP Server: http://localhost:8080"
    echo ""
    
    echo -e "${BLUE}Default Credentials:${NC}"
    echo "n8n: aegis-admin / (password from .env)"
    echo "Neo4j: neo4j / (password from .env)"
    echo ""
}

show_next_steps() {
    print_step "Deployment complete! Next steps:"
    
    echo -e "\n${GREEN}1. Configure your testing scope:${NC}"
    echo "   Edit config/scope.json with your target IP ranges and rules"
    
    echo -e "\n${GREEN}2. Import n8n workflows:${NC}"
    echo "   - Access http://localhost:5678"
    echo "   - Import workflows from the workflows/ directory"
    echo "   - Configure credentials for integrations"
    
    echo -e "\n${GREEN}3. Configure integrations (optional):${NC}"
    echo "   - Set up Slack webhooks for notifications"
    echo "   - Configure Jira for issue tracking"
    echo "   - Set up Notion for dashboard reporting"
    
    echo -e "\n${GREEN}4. Start an engagement:${NC}"
    echo "   - Activate the main OODA loop workflow in n8n"
    echo "   - Monitor progress through logs and dashboards"
    echo "   - Review findings in real-time"
    
    echo -e "\n${GREEN}5. Monitor and manage:${NC}"
    echo "   - Check logs: docker-compose logs -f"
    echo "   - Monitor resources: docker stats"
    echo "   - Review reports in reports/ directory"
}

cleanup_on_error() {
    print_error "Deployment failed. Cleaning up..."
    docker-compose down -v
    exit 1
}

# Main deployment flow
main() {
    print_banner
    
    # Set trap for cleanup on error
    trap cleanup_on_error ERR
    
    check_prerequisites
    check_docker_running
    setup_environment
    validate_environment
    deploy_infrastructure
    wait_for_services
    initialize_databases
    show_status
    show_next_steps
    
    print_success "Project Aegis deployment completed successfully!"
    echo -e "\n${BLUE}For support and documentation, see README.md${NC}"
}

# Handle command line arguments
case "${1:-deploy}" in
    "deploy")
        main
        ;;
    "stop")
        print_step "Stopping Project Aegis..."
        docker-compose down
        print_success "Project Aegis stopped"
        ;;
    "restart")
        print_step "Restarting Project Aegis..."
        docker-compose restart
        print_success "Project Aegis restarted"
        ;;
    "logs")
        docker-compose logs -f ${2:-}
        ;;
    "shell")
        service=${2:-n8n}
        docker-compose exec $service /bin/bash
        ;;
    "backup")
        print_step "Creating backup..."
        backup_dir="data/backups/$(date +%Y%m%d_%H%M%S)"
        mkdir -p $backup_dir
        
        # Backup databases
        docker-compose exec -T redis redis-cli -a $(grep REDIS_PASSWORD .env | cut -d'=' -f2) SAVE
        docker-compose exec -T neo4j neo4j-admin database dump --to-path=/backups
        
        # Copy data
        docker-compose exec -T redis cat /data/dump.rdb > $backup_dir/redis.dump.rdb
        docker cp $(docker-compose ps -q neo4j):/data/databases $backup_dir/neo4j
        
        print_success "Backup created at $backup_dir"
        ;;
    "update")
        print_step "Updating Project Aegis..."
        docker-compose pull
        docker-compose up -d
        print_success "Update complete"
        ;;
    *)
        echo "Usage: $0 {deploy|stop|restart|logs|shell|backup|update}"
        echo ""
        echo "Commands:"
        echo "  deploy    - Full deployment (default)"
        echo "  stop      - Stop all services"
        echo "  restart   - Restart all services"
        echo "  logs      - View logs (optionally specify service)"
        echo "  shell     - Get shell access to service (default: n8n)"
        echo "  backup    - Create backup of databases"
        echo "  update    - Update to latest images"
        exit 1
        ;;
esac