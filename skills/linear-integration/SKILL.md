---
name: linear-integration
description: Integrate with Linear for project management, issue tracking, and team collaboration. Use when managing software development workflows, tracking bugs, planning sprints, or coordinating team tasks across BodyPulse, TradeNavAI, and other portfolio ventures.
---

# Linear Integration

Connect to Linear's GraphQL API for comprehensive project management across your portfolio companies.

## Quick Start

```bash
# Set your Linear API key
export LINEAR_API_KEY="your_api_key_here"

# Create a new issue
linear create-issue --title "Fix user authentication bug" --team "BodyPulse" --priority "high"

# List active issues
linear list-issues --team "TradeNavAI" --status "In Progress"

# Update issue status
linear update-issue --id "BODY-123" --status "Done"
```

## Core Functions

### Issue Management
- Create issues with labels, priorities, and assignees
- Update issue status, description, and metadata
- Comment on issues for team communication
- Search and filter issues across teams
- Track issue relationships and dependencies

### Project & Sprint Planning
- Create and manage projects
- Plan sprints with issue assignment
- Track velocity and team performance
- Manage project roadmaps and milestones

### Team Collaboration
- Assign issues to team members
- Set priorities and due dates
- Add labels for categorization
- Track time estimates and actuals

## Authentication

Linear uses API key authentication. Get your key from Linear Settings > API.

```bash
export LINEAR_API_KEY="lin_api_..."
```

## Scripts

### linear-cli.py
Main command-line interface for Linear operations:
- Issue CRUD operations
- Project management
- Team coordination
- Sprint planning

### linear-sync.py
Sync Linear issues with external systems:
- Export to CSV/JSON
- Sync with GitHub issues
- Backup project data
- Generate reports

## References

### Linear GraphQL Schema
See `references/linear-graphql.md` for complete API documentation including:
- Issue mutations and queries
- Team management operations
- Project structure
- Label and priority systems

### Portfolio Integration Guide
See `references/portfolio-integration.md` for:
- Team setup for BodyPulse, TradeNavAI, CedarRidge ventures
- Issue templates for each business
- Workflow automation patterns
- Reporting and analytics setup

## Common Workflows

### Bug Tracking
1. Create issue with bug label and high priority
2. Assign to developer with relevant context
3. Track through investigation → fix → testing → deployment
4. Update stakeholders with progress comments

### Feature Development
1. Create epic issue for major feature
2. Break down into sub-issues for implementation
3. Assign to sprint with time estimates
4. Track progress through development phases

### Sprint Planning
1. Review backlog and prioritize issues
2. Assign issues to upcoming sprint
3. Set time estimates and dependencies
4. Monitor sprint progress and adjust

## Error Handling

Linear API returns structured error messages. Common issues:
- Invalid API key: Check LINEAR_API_KEY environment variable
- Rate limiting: Implement exponential backoff
- Permission errors: Verify team access rights
- GraphQL errors: Check query syntax and field validity