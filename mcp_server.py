#!/usr/bin/env python3
"""
GitHub Organization Statistics MCP Server
========================================

An MCP (Model Context Protocol) server that exposes GitHub organization
statistics and analysis capabilities through a standardized API interface.

This server leverages the existing github_org_stats.py functionality to provide:
- Organization overview and statistics
- Repository analysis and metrics
- Contributor insights and activity
- Code quality and security analysis
- Multi-organization support

Author: Generated based on github-org-stats by Zohar Babin
License: MIT
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from pathlib import Path

# MCP Server imports
try:
    import mcp.types as types
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
except ImportError:
    print("Error: MCP server dependencies not found")
    print("Please install: pip install mcp")
    sys.exit(1)

# Import existing github_org_stats functionality
try:
    from github_org_stats import (
        GitHubAppTokenManager,
        get_installation_id,
        get_commit_stats,
        get_code_bytes,
        get_repo_topics,
        get_submodules_info,
        get_sbom_deps,
        get_primary_contributors,
        get_repo_teams,
        get_repo_collaborators,
        get_repo_admins,
        get_branches_tags_counts,
        get_release_info,
        get_actions_info,
        get_default_branch_protection,
        get_latest_commit_info,
        sanitize_language_names,
        setup_logging,
    )
    from github import Github
    from github.GithubException import GithubException
except ImportError as e:
    print(f"Error: Missing github_org_stats dependencies: {e}")
    print("Please install: pip install -e .")
    sys.exit(1)

# =============================================================================
# MCP SERVER CONFIGURATION
# =============================================================================

SERVER_NAME = "github-org-stats"
SERVER_VERSION = "1.0.0"

# Configure logging
logger = setup_logging("INFO")

# =============================================================================
# GITHUB CLIENT MANAGER
# =============================================================================


class GitHubClientManager:
    """Manages GitHub authentication and client instances."""

    def __init__(self):
        self.token_manager = None
        self.github_client = None
        self.auth_method = None

    def authenticate_with_token(self, token: str) -> bool:
        """Authenticate using personal access token."""
        try:
            self.github_client = Github(token)
            self.auth_method = "token"
            # Test authentication
            self.github_client.get_user().login
            logger.info("Successfully authenticated with personal access token")
            return True
        except Exception as e:
            logger.error(f"Token authentication failed: {e}")
            return False

    def authenticate_with_app(
        self, app_id: int, private_key: str, installation_id: int
    ) -> bool:
        """Authenticate using GitHub App."""
        try:
            self.token_manager = GitHubAppTokenManager(app_id, private_key)
            token = self.token_manager.get_installation_token(installation_id)
            self.github_client = Github(token)
            self.auth_method = "app"
            logger.info("Successfully authenticated with GitHub App")
            return True
        except Exception as e:
            logger.error(f"GitHub App authentication failed: {e}")
            return False

    def get_client(self) -> Github:
        """Get the authenticated GitHub client."""
        if not self.github_client:
            raise ValueError(
                "Not authenticated. Call authenticate_with_token or "
                "authenticate_with_app first."
            )
        return self.github_client


# Global client manager
client_manager = GitHubClientManager()

# =============================================================================
# MCP SERVER SETUP
# =============================================================================

server = Server(SERVER_NAME)


@server.list_tools()
async def handle_list_tools() -> List[types.Tool]:
    """Return list of available tools."""
    return [
        types.Tool(
            name="authenticate_token",
            description="Authenticate with GitHub using personal access token",
            inputSchema={
                "type": "object",
                "properties": {
                    "token": {
                        "type": "string",
                        "description": "GitHub personal access token",
                    }
                },
                "required": ["token"],
            },
        ),
        types.Tool(
            name="authenticate_app",
            description="Authenticate with GitHub using GitHub App",
            inputSchema={
                "type": "object",
                "properties": {
                    "app_id": {"type": "integer", "description": "GitHub App ID"},
                    "private_key": {
                        "type": "string",
                        "description": "GitHub App private key (PEM format)",
                    },
                    "installation_id": {
                        "type": "integer",
                        "description": "GitHub App installation ID",
                    },
                },
                "required": ["app_id", "private_key", "installation_id"],
            },
        ),
        types.Tool(
            name="get_organization_overview",
            description="Get overview statistics for a GitHub organization",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "string",
                        "description": "GitHub organization name",
                    },
                    "max_repos": {
                        "type": "integer",
                        "description": (
                            "Maximum number of repositories to analyze (default: 100)"
                        ),
                        "default": 100,
                    },
                    "include_forks": {
                        "type": "boolean",
                        "description": "Include forked repositories",
                        "default": False,
                    },
                    "include_archived": {
                        "type": "boolean",
                        "description": "Include archived repositories",
                        "default": False,
                    },
                },
                "required": ["organization"],
            },
        ),
        types.Tool(
            name="get_repository_details",
            description="Get detailed information about a specific repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "repository": {
                        "type": "string",
                        "description": "Repository name in format 'owner/repo'",
                    },
                    "include_contributors": {
                        "type": "boolean",
                        "description": "Include contributor analysis",
                        "default": True,
                    },
                    "include_dependencies": {
                        "type": "boolean",
                        "description": "Include dependency analysis",
                        "default": True,
                    },
                    "days_back": {
                        "type": "integer",
                        "description": "Number of days to look back for activity",
                        "default": 30,
                    },
                },
                "required": ["repository"],
            },
        ),
        types.Tool(
            name="get_organization_issues",
            description="Get issues statistics for an organization",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "string",
                        "description": "GitHub organization name",
                    },
                    "state": {
                        "type": "string",
                        "enum": ["open", "closed", "all"],
                        "description": "Issue state filter",
                        "default": "open",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of issues to return",
                        "default": 50,
                    },
                },
                "required": ["organization"],
            },
        ),
        types.Tool(
            name="get_contributor_analysis",
            description="Get contributor analysis for repositories",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "string",
                        "description": "GitHub organization name",
                    },
                    "repository": {
                        "type": "string",
                        "description": (
                            "Specific repository name (optional, analyzes all org "
                            "repos if not provided)"
                        ),
                    },
                    "exclude_bots": {
                        "type": "boolean",
                        "description": "Exclude bot accounts from analysis",
                        "default": True,
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of contributors to return",
                        "default": 20,
                    },
                },
                "required": ["organization"],
            },
        ),
        types.Tool(
            name="get_language_statistics",
            description="Get language statistics for an organization or repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "string",
                        "description": "GitHub organization name",
                    },
                    "repository": {
                        "type": "string",
                        "description": "Specific repository name (optional)",
                    },
                },
                "required": ["organization"],
            },
        ),
        types.Tool(
            name="search_repositories",
            description="Search repositories within an organization",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "string",
                        "description": "GitHub organization name",
                    },
                    "query": {
                        "type": "string",
                        "description": "Search query (language, topic, etc.)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results",
                        "default": 20,
                    },
                },
                "required": ["organization"],
            },
        ),
    ]


# =============================================================================
# TOOL HANDLERS
# =============================================================================


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: Dict[str, Any]
) -> List[types.TextContent]:
    """Handle tool calls."""

    try:
        if name == "authenticate_token":
            return await handle_authenticate_token(arguments)
        elif name == "authenticate_app":
            return await handle_authenticate_app(arguments)
        elif name == "get_organization_overview":
            return await handle_get_organization_overview(arguments)
        elif name == "get_repository_details":
            return await handle_get_repository_details(arguments)
        elif name == "get_organization_issues":
            return await handle_get_organization_issues(arguments)
        elif name == "get_contributor_analysis":
            return await handle_get_contributor_analysis(arguments)
        elif name == "get_language_statistics":
            return await handle_get_language_statistics(arguments)
        elif name == "search_repositories":
            return await handle_search_repositories(arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        logger.error(f"Error in tool {name}: {e}")
        return [
            types.TextContent(
                type="text",
                text=json.dumps(
                    {
                        "error": str(e),
                        "tool": name,
                        "timestamp": datetime.now().isoformat(),
                    }
                ),
            )
        ]


async def handle_authenticate_token(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle token authentication."""
    token = arguments.get("token")

    if not token:
        raise ValueError("Token is required")

    success = client_manager.authenticate_with_token(token)

    return [
        types.TextContent(
            type="text",
            text=json.dumps(
                {
                    "success": success,
                    "auth_method": "token",
                    "timestamp": datetime.now().isoformat(),
                }
            ),
        )
    ]


async def handle_authenticate_app(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """Handle GitHub App authentication."""
    app_id = arguments.get("app_id")
    private_key = arguments.get("private_key")
    installation_id = arguments.get("installation_id")

    if not all([app_id, private_key, installation_id]):
        raise ValueError("app_id, private_key, and installation_id are required")

    success = client_manager.authenticate_with_app(app_id, private_key, installation_id)

    return [
        types.TextContent(
            type="text",
            text=json.dumps(
                {
                    "success": success,
                    "auth_method": "app",
                    "timestamp": datetime.now().isoformat(),
                }
            ),
        )
    ]


async def handle_get_organization_overview(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle organization overview request."""
    organization = arguments.get("organization")
    max_repos = arguments.get("max_repos", 100)
    include_forks = arguments.get("include_forks", False)
    include_archived = arguments.get("include_archived", False)

    if not organization:
        raise ValueError("Organization name is required")

    client = client_manager.get_client()

    try:
        org = client.get_organization(organization)
        repos = list(org.get_repos())

        # Filter repositories
        filtered_repos = []
        for repo in repos[:max_repos]:
            if not include_forks and repo.fork:
                continue
            if not include_archived and repo.archived:
                continue
            filtered_repos.append(repo)

        # Collect overview statistics
        overview = {
            "organization": organization,
            "total_repositories": len(repos),
            "analyzed_repositories": len(filtered_repos),
            "total_stars": sum(repo.stargazers_count for repo in filtered_repos),
            "total_forks": sum(repo.forks_count for repo in filtered_repos),
            "total_open_issues": sum(repo.open_issues_count for repo in filtered_repos),
            "languages": {},
            "repository_summary": [],
        }

        # Language statistics
        language_bytes = {}
        for repo in filtered_repos:
            try:
                languages = repo.get_languages()
                for lang, bytes_count in languages.items():
                    language_bytes[lang] = language_bytes.get(lang, 0) + bytes_count
            except Exception:
                # Skip language stats for repos that can't be analyzed
                continue

        overview["languages"] = dict(
            sorted(language_bytes.items(), key=lambda x: x[1], reverse=True)
        )

        # Repository summary
        for repo in filtered_repos[:20]:  # Limit to first 20 for overview
            overview["repository_summary"].append(
                {
                    "name": repo.name,
                    "full_name": repo.full_name,
                    "description": repo.description,
                    "stars": repo.stargazers_count,
                    "forks": repo.forks_count,
                    "open_issues": repo.open_issues_count,
                    "language": repo.language,
                    "updated_at": (
                        repo.updated_at.isoformat() if repo.updated_at else None
                    ),
                    "archived": repo.archived,
                    "fork": repo.fork,
                }
            )

        return [types.TextContent(type="text", text=json.dumps(overview, indent=2))]

    except Exception as e:
        raise ValueError(f"Failed to get organization overview: {e}")


async def handle_get_repository_details(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle repository details request."""
    repository = arguments.get("repository")
    include_contributors = arguments.get("include_contributors", True)
    include_dependencies = arguments.get("include_dependencies", True)
    days_back = arguments.get("days_back", 30)

    if not repository:
        raise ValueError("Repository name is required")

    client = client_manager.get_client()

    try:
        repo = client.get_repo(repository)

        # Basic repository information
        details = {
            "name": repo.name,
            "full_name": repo.full_name,
            "description": repo.description,
            "owner": repo.owner.login,
            "stars": repo.stargazers_count,
            "forks": repo.forks_count,
            "open_issues": repo.open_issues_count,
            "watchers": repo.watchers_count,
            "language": repo.language,
            "created_at": repo.created_at.isoformat() if repo.created_at else None,
            "updated_at": repo.updated_at.isoformat() if repo.updated_at else None,
            "pushed_at": repo.pushed_at.isoformat() if repo.pushed_at else None,
            "size": repo.size,
            "archived": repo.archived,
            "fork": repo.fork,
            "default_branch": repo.default_branch,
            "license": repo.license.name if repo.license else None,
            "topics": get_repo_topics(repo),
            "submodules": get_submodules_info(repo),
        }

        # Add language statistics
        details["languages"] = get_code_bytes(repo)

        # Add commit statistics
        details["commit_stats"] = get_commit_stats(repo, days_back)

        # Add branches and tags
        details["branches_tags"] = get_branches_tags_counts(repo)

        # Add release information
        details["releases"] = get_release_info(repo)

        # Add GitHub Actions info
        details["actions"] = get_actions_info(repo)

        # Add branch protection
        details["branch_protection"] = get_default_branch_protection(repo)

        # Add latest commit info
        details["latest_commit"] = get_latest_commit_info(repo)

        # Add teams and collaborators
        details["teams"] = get_repo_teams(repo)
        details["collaborators"] = get_repo_collaborators(repo)
        details["admins"] = get_repo_admins(repo)

        # Add contributors if requested
        if include_contributors:
            details["contributors"] = get_primary_contributors(repo, limit=10)

        # Add dependencies if requested
        if include_dependencies:
            details["dependencies"] = get_sbom_deps(repo)

        return [types.TextContent(type="text", text=json.dumps(details, indent=2))]

    except Exception as e:
        raise ValueError(f"Failed to get repository details: {e}")


async def handle_get_organization_issues(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle organization issues request."""
    organization = arguments.get("organization")
    state = arguments.get("state", "open")
    limit = arguments.get("limit", 50)

    if not organization:
        raise ValueError("Organization name is required")

    client = client_manager.get_client()

    try:
        org = client.get_organization(organization)

        # Get issues from all repositories
        issues = []
        repos = list(org.get_repos())

        for repo in repos[:10]:  # Limit to first 10 repos to avoid API limits
            try:
                repo_issues = list(repo.get_issues(state=state)[: limit // 10])
                for issue in repo_issues:
                    issues.append(
                        {
                            "id": issue.id,
                            "number": issue.number,
                            "title": issue.title,
                            "state": issue.state,
                            "repository": issue.repository.full_name,
                            "user": issue.user.login,
                            "created_at": (
                                issue.created_at.isoformat()
                                if issue.created_at
                                else None
                            ),
                            "updated_at": (
                                issue.updated_at.isoformat()
                                if issue.updated_at
                                else None
                            ),
                            "comments": issue.comments,
                            "labels": [label.name for label in issue.labels],
                            "assignees": [
                                assignee.login for assignee in issue.assignees
                            ],
                        }
                    )
            except Exception:
                continue

        # Sort by creation date (newest first)
        issues.sort(key=lambda x: x["created_at"], reverse=True)

        # Limit results
        issues = issues[:limit]

        return [
            types.TextContent(
                type="text",
                text=json.dumps(
                    {
                        "organization": organization,
                        "state": state,
                        "total_issues": len(issues),
                        "issues": issues,
                    },
                    indent=2,
                ),
            )
        ]

    except Exception as e:
        raise ValueError(f"Failed to get organization issues: {e}")


async def handle_get_contributor_analysis(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle contributor analysis request."""
    organization = arguments.get("organization")
    repository = arguments.get("repository")
    limit = arguments.get("limit", 20)

    if not organization:
        raise ValueError("Organization name is required")

    client = client_manager.get_client()

    try:
        if repository:
            # Analyze specific repository
            repo = client.get_repo(f"{organization}/{repository}")
            contributors = get_primary_contributors(repo, limit=limit)

            result = {
                "organization": organization,
                "repository": repository,
                "contributors": contributors,
            }
        else:
            # Analyze all repositories in organization
            org = client.get_organization(organization)
            repos = list(org.get_repos()[:20])  # Limit to first 20 repos

            all_contributors = {}
            for repo in repos:
                try:
                    repo_contributors = get_primary_contributors(repo, limit=limit)
                    for contributor in repo_contributors:
                        username = contributor["username"]
                        if username not in all_contributors:
                            all_contributors[username] = {
                                "username": username,
                                "contributions": 0,
                                "repositories": [],
                            }

                        all_contributors[username]["contributions"] += contributor[
                            "contributions"
                        ]
                        all_contributors[username]["repositories"].append(repo.name)
                except Exception:
                    continue

            # Sort by contributions
            sorted_contributors = sorted(
                all_contributors.values(),
                key=lambda x: x["contributions"],
                reverse=True,
            )

            result = {
                "organization": organization,
                "repositories_analyzed": len(repos),
                "contributors": sorted_contributors[:limit],
            }

        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        raise ValueError(f"Failed to get contributor analysis: {e}")


async def handle_get_language_statistics(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle language statistics request."""
    organization = arguments.get("organization")
    repository = arguments.get("repository")

    if not organization:
        raise ValueError("Organization name is required")

    client = client_manager.get_client()

    try:
        if repository:
            # Get language stats for specific repository
            repo = client.get_repo(f"{organization}/{repository}")
            languages = get_code_bytes(repo)

            result = {
                "organization": organization,
                "repository": repository,
                "languages": languages,
            }
        else:
            # Get language stats for entire organization
            org = client.get_organization(organization)
            repos = list(org.get_repos()[:50])  # Limit to first 50 repos

            org_languages = {}
            repo_language_data = []

            for repo in repos:
                try:
                    repo_languages = get_code_bytes(repo)
                    if repo_languages:
                        repo_language_data.append(
                            {
                                "repository": repo.name,
                                "languages": repo_languages,
                                "primary_language": (
                                    max(repo_languages.items(), key=lambda x: x[1])[0]
                                    if repo_languages
                                    else None
                                ),
                            }
                        )

                        # Aggregate organization languages
                        for lang, bytes_count in repo_languages.items():
                            org_languages[lang] = (
                                org_languages.get(lang, 0) + bytes_count
                            )
                except Exception:
                    continue

            # Sort languages by bytes
            sorted_org_languages = dict(
                sorted(org_languages.items(), key=lambda x: x[1], reverse=True)
            )

            result = {
                "organization": organization,
                "repositories_analyzed": len(repo_language_data),
                "organization_languages": sorted_org_languages,
                "repository_breakdown": repo_language_data,
            }

        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        raise ValueError(f"Failed to get language statistics: {e}")


async def handle_search_repositories(
    arguments: Dict[str, Any],
) -> List[types.TextContent]:
    """Handle repository search request."""
    organization = arguments.get("organization")
    query = arguments.get("query", "")
    limit = arguments.get("limit", 20)

    if not organization:
        raise ValueError("Organization name is required")

    client = client_manager.get_client()

    try:
        org = client.get_organization(organization)
        repos = list(org.get_repos())

        # Simple search implementation
        matching_repos = []
        query_lower = query.lower()

        for repo in repos:
            repo_match = {
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description or "",
                "language": repo.language or "",
                "topics": get_repo_topics(repo),
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "updated_at": repo.updated_at.isoformat() if repo.updated_at else None,
            }

            # Check if repository matches query
            match_score = 0
            if query_lower in repo.name.lower():
                match_score += 3
            if query_lower in (repo.description or "").lower():
                match_score += 2
            if query_lower in (repo.language or "").lower():
                match_score += 2
            if any(query_lower in topic.lower() for topic in repo_match["topics"]):
                match_score += 1

            if match_score > 0 or not query:
                repo_match["match_score"] = match_score
                matching_repos.append(repo_match)

        # Sort by match score and stars
        matching_repos.sort(key=lambda x: (-x["match_score"], -x["stars"]))

        # Limit results
        matching_repos = matching_repos[:limit]

        return [
            types.TextContent(
                type="text",
                text=json.dumps(
                    {
                        "organization": organization,
                        "query": query,
                        "total_matches": len(matching_repos),
                        "repositories": matching_repos,
                    },
                    indent=2,
                ),
            )
        ]

    except Exception as e:
        raise ValueError(f"Failed to search repositories: {e}")


# =============================================================================
# SERVER ENTRY POINT
# =============================================================================


async def main():
    """Main server entry point."""
    logger.info(f"Starting GitHub Organization Statistics MCP Server v{SERVER_VERSION}")

    # Check for environment variables for auto-authentication
    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        logger.info("Attempting auto-authentication with GITHUB_TOKEN")
        client_manager.authenticate_with_token(github_token)

    github_app_id = os.getenv("GITHUB_APP_ID")
    github_private_key = os.getenv("GITHUB_PRIVATE_KEY")
    github_installation_id = os.getenv("GITHUB_INSTALLATION_ID")

    if github_app_id and github_private_key and github_installation_id:
        logger.info(
            "Attempting auto-authentication with GitHub App environment variables"
        )
        try:
            app_id = int(github_app_id)
            installation_id = int(github_installation_id)
            client_manager.authenticate_with_app(
                app_id, github_private_key, installation_id
            )
        except ValueError as e:
            logger.warning(f"Failed to parse GitHub App environment variables: {e}")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
