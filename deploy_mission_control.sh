#!/bin/bash
# Mission Control Production Deployment Script
# Auto-deploys enhanced Mission Control to Vercel with BodyPulse integration

set -e

echo "🚀 Mission Control Production Deployment Starting..."

# Configuration
PROJECT_NAME="mission-control-bodypulse"
GITHUB_REPO="https://github.com/SgtVicious/openclaw-dashboard.git"
VERCEL_PROJECT_NAME="mission-control-bodypulse"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Vercel CLI is installed
check_vercel_cli() {
    if ! command -v vercel &> /dev/null; then
        log_info "Installing Vercel CLI..."
        npm install -g vercel
    else
        log_success "Vercel CLI is already installed"
    fi
}

# Create production-ready React app structure
create_production_structure() {
    log_info "Creating production React app structure..."
    
    # Create React app directory
    mkdir -p mission-control-pro/src/components
    mkdir -p mission-control-pro/src/hooks
    mkdir -p mission-control-pro/src/utils
    mkdir -p mission-control-pro/src/services
    mkdir -p mission-control-pro/public
    
    cd mission-control-pro
    
    # Initialize npm project
    npm init -y
    
    # Install dependencies
    log_info "Installing production dependencies..."
    npm install react react-dom react-router-dom recharts lucide-react date-fns
    npm install --save-dev @vitejs/plugin-react vite @types/react @types/react-dom
    
    log_success "Production structure created"
}

# Deploy to Vercel
deploy_to_vercel() {
    log_info "Deploying to Vercel..."
    
    cd mission-control-pro
    
    # Build the project
    npm run build
    
    # Deploy to Vercel
    vercel --prod --yes
    
    log_success "Deployed to Vercel successfully!"
}

# Main execution
main() {
    log_info "Starting Mission Control production deployment..."
    
    check_vercel_cli
    create_production_structure
    
    # Create the React components
    create_app_component
    create_dashboard_component
    create_office_floor_component
    create_budget_panel_component
    create_activity_feed_component
    create_remaining_components
    create_css_styles
    create_vite_config
    create_index_html
    
    deploy_to_vercel
    
    log_success "🎉 Mission Control deployment completed!"
    log_info "Your Mission Control dashboard should be live at your Vercel URL"
}

# Run main function
main "$@"