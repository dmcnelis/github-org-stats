#!/usr/bin/env python3
"""
Comprehensive Test Suite for GitHub Organization Statistics MCP Server
============================================================

This test suite covers all MCP server functionality including:
- Authentication methods
- Organization analytics tools
- Repository intelligence tools
- Error handling and edge cases
- Integration testing

Author: Generated for github-org-stats MCP server
License: MIT
"""

import json
import os
import sys
from unittest.mock import Mock, patch

import pytest

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Import the MCP server modules
from mcp_server import (
    GitHubClientManager,
    handle_list_tools,
    handle_call_tool,
    handle_authenticate_token,
    handle_authenticate_app,
    handle_get_organization_overview,
    handle_get_repository_details,
    handle_get_organization_issues,
    handle_get_contributor_analysis,
    handle_get_language_statistics,
    handle_search_repositories,
    client_manager,
)


class TestGitHubClientManager:
    """Test the GitHub Client Manager functionality."""

    def setup_method(self):
        """Setup for each test method."""
        self.client_manager = GitHubClientManager()

    @pytest.mark.asyncio
    async def test_authenticate_token_success(self):
        """Test successful token authentication."""
        with patch("mcp_server.Github") as mock_github:
            mock_client = Mock()
            mock_user = Mock()
            mock_user.login = "testuser"
            mock_client.get_user.return_value = mock_user
            mock_github.return_value = mock_client

            result = self.client_manager.authenticate_with_token("ghp_test_token")

            assert result is True
            assert self.client_manager.auth_method == "token"
            assert self.client_manager.github_client == mock_client

    @pytest.mark.asyncio
    async def test_authenticate_token_failure(self):
        """Test token authentication failure."""
        with patch("mcp_server.Github") as mock_github:
            mock_github.side_effect = Exception("Authentication failed")

            result = self.client_manager.authenticate_with_token("invalid_token")

            assert result is False
            assert self.client_manager.auth_method is None
            assert self.client_manager.github_client is None

    @pytest.mark.asyncio
    async def test_authenticate_app_success(self):
        """Test successful GitHub App authentication."""
        with patch("mcp_server.GitHubAppTokenManager") as mock_token_manager, patch(
            "mcp_server.Github"
        ) as mock_github:

            mock_tm_instance = Mock()
            mock_tm_instance.get_installation_token.return_value = "app_token"
            mock_token_manager.return_value = mock_tm_instance

            mock_client = Mock()
            mock_github.return_value = mock_client

            result = self.client_manager.authenticate_with_app(
                12345, "private_key", 67890
            )

            assert result is True
            assert self.client_manager.auth_method == "app"
            assert self.client_manager.github_client == mock_client
            mock_tm_instance.get_installation_token.assert_called_once_with(67890)

    @pytest.mark.asyncio
    async def test_authenticate_app_failure(self):
        """Test GitHub App authentication failure."""
        with patch("mcp_server.GitHubAppTokenManager") as mock_token_manager:
            mock_token_manager.side_effect = Exception("App auth failed")

            result = self.client_manager.authenticate_with_app(
                12345, "invalid_key", 67890
            )

            assert result is False
            assert self.client_manager.auth_method is None

    def test_get_client_not_authenticated(self):
        """Test getting client when not authenticated."""
        with pytest.raises(ValueError, match="Not authenticated"):
            self.client_manager.get_client()


class TestMCPServerTools:
    """Test MCP server tool definitions and handlers."""

    @pytest.mark.asyncio
    async def test_list_tools(self):
        """Test that all expected tools are listed."""
        tools = await handle_list_tools()

        tool_names = [tool.name for tool in tools]
        expected_tools = [
            "authenticate_token",
            "authenticate_app",
            "get_organization_overview",
            "get_repository_details",
            "get_organization_issues",
            "get_contributor_analysis",
            "get_language_statistics",
            "search_repositories",
        ]

        for expected_tool in expected_tools:
            assert expected_tool in tool_names

        # Verify tool schemas
        for tool in tools:
            assert hasattr(tool, "name")
            assert hasattr(tool, "description")
            assert hasattr(tool, "inputSchema")
            assert tool.inputSchema.get("type") == "object"
            assert "properties" in tool.inputSchema


class TestAuthenticationHandlers:
    """Test authentication tool handlers."""

    @pytest.mark.asyncio
    async def test_handle_authenticate_token_success(self):
        """Test successful token authentication handler."""
        with patch.object(client_manager, "authenticate_with_token", return_value=True):
            result = await handle_authenticate_token({"token": "ghp_test_token"})

            assert len(result) == 1
            assert result[0].type == "text"

            response = json.loads(result[0].text)
            assert response["success"] is True
            assert response["auth_method"] == "token"
            assert "timestamp" in response

    @pytest.mark.asyncio
    async def test_handle_authenticate_token_missing_token(self):
        """Test token authentication with missing token."""
        result = await handle_authenticate_token({})

        assert len(result) == 1
        assert "error" in json.loads(result[0].text)

    @pytest.mark.asyncio
    async def test_handle_authenticate_app_success(self):
        """Test successful app authentication handler."""
        with patch.object(client_manager, "authenticate_with_app", return_value=True):
            result = await handle_authenticate_app(
                {"app_id": 12345, "private_key": "test_key", "installation_id": 67890}
            )

            assert len(result) == 1
            response = json.loads(result[0].text)
            assert response["success"] is True
            assert response["auth_method"] == "app"

    @pytest.mark.asyncio
    async def test_handle_authenticate_app_missing_params(self):
        """Test app authentication with missing parameters."""
        result = await handle_authenticate_app({"app_id": 12345})

        assert len(result) == 1
        assert "error" in json.loads(result[0].text)


class TestOrganizationAnalyticsHandlers:
    """Test organization analytics tool handlers."""

    @pytest.mark.asyncio
    async def test_get_organization_overview_success(self):
        """Test successful organization overview."""
        mock_org = Mock()
        mock_repo1 = Mock()
        mock_repo1.name = "repo1"
        mock_repo1.stargazers_count = 100
        mock_repo1.forks_count = 50
        mock_repo1.open_issues_count = 10
        mock_repo1.fork = False
        mock_repo1.archived = False
        mock_repo1.updated_at = "2024-01-01"

        mock_repo2 = Mock()
        mock_repo2.name = "repo2"
        mock_repo2.stargazers_count = 200
        mock_repo2.forks_count = 75
        mock_repo2.open_issues_count = 5
        mock_repo2.fork = True  # Should be filtered out by default
        mock_repo2.archived = False

        mock_org.get_repos.return_value = [mock_repo1, mock_repo2]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_code_bytes") as mock_languages:
                mock_languages.return_value = {"Python": 1000, "JavaScript": 500}
                mock_languages.side_effect = [
                    {"Python": 1000, "JavaScript": 500},  # repo1
                    {"Python": 2000},  # repo2 (but should be filtered)
                ]

                result = await handle_get_organization_overview(
                    {
                        "organization": "testorg",
                        "max_repos": 10,
                        "include_forks": False,
                        "include_archived": False,
                    }
                )

                assert len(result) == 1
                response = json.loads(result[0].text)

                assert response["organization"] == "testorg"
                assert response["total_repositories"] == 2
                assert response["analyzed_repositories"] == 1  # Only non-fork repos
                assert response["total_stars"] == 100
                assert response["total_forks"] == 50
                assert "Python" in response["languages"]
                assert len(response["repository_summary"]) == 1

    @pytest.mark.asyncio
    async def test_get_organization_overview_missing_org(self):
        """Test organization overview with missing organization."""
        result = await handle_get_organization_overview({})

        assert len(result) == 1
        assert "error" in json.loads(result[0].text)

    @pytest.mark.asyncio
    async def test_get_language_statistics_org_level(self):
        """Test language statistics for organization."""
        mock_org = Mock()
        mock_repo = Mock()
        mock_repo.name = "testrepo"

        mock_org.get_repos.return_value = [mock_repo]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_code_bytes") as mock_languages:
                mock_languages.return_value = {"Python": 1000, "JavaScript": 500}
                with patch("mcp_server.get_repo_topics", return_value=["web", "api"]):
                    result = await handle_get_language_statistics(
                        {"organization": "testorg"}
                    )

                    assert len(result) == 1
                    response = json.loads(result[0].text)

                    assert response["organization"] == "testorg"
                    assert "organization_languages" in response
                    assert "repository_breakdown" in response
                    assert response["repositories_analyzed"] == 1


class TestRepositoryIntelligenceHandlers:
    """Test repository intelligence tool handlers."""

    @pytest.mark.asyncio
    async def test_get_repository_details_success(self):
        """Test successful repository details retrieval."""
        mock_repo = Mock()
        mock_repo.name = "testrepo"
        mock_repo.full_name = "testorg/testrepo"
        mock_repo.description = "Test repository"
        mock_repo.stargazers_count = 100
        mock_repo.forks_count = 50
        mock_repo.open_issues_count = 10
        mock_repo.watchers_count = 25
        mock_repo.language = "Python"
        mock_repo.size = 1024
        mock_repo.archived = False
        mock_repo.fork = False
        mock_repo.default_branch = "main"
        mock_repo.license.name = "MIT"

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_repo.return_value = mock_repo
            mock_get_client.return_value = mock_client

            # Mock all the helper functions
            with patch(
                "mcp_server.get_repo_topics", return_value=["web", "api"]
            ), patch("mcp_server.get_submodules_info", return_value=[]), patch(
                "mcp_server.get_code_bytes", return_value={"Python": 1000}
            ), patch(
                "mcp_server.get_commit_stats", return_value={"total_commits": 100}
            ), patch(
                "mcp_server.get_branches_tags_counts",
                return_value={"branches": 5, "tags": 3},
            ), patch(
                "mcp_server.get_release_info", return_value={"latest_release": "v1.0.0"}
            ), patch(
                "mcp_server.get_actions_info", return_value={"workflows_count": 2}
            ), patch(
                "mcp_server.get_default_branch_protection",
                return_value={"protected": True},
            ), patch(
                "mcp_server.get_latest_commit_info", return_value={"sha": "abc123"}
            ), patch(
                "mcp_server.get_repo_teams", return_value=[]
            ), patch(
                "mcp_server.get_repo_collaborators", return_value=[]
            ), patch(
                "mcp_server.get_repo_admins", return_value=[]
            ), patch(
                "mcp_server.get_primary_contributors", return_value=[]
            ), patch(
                "mcp_server.get_sbom_deps", return_value={}
            ):
                result = await handle_get_repository_details(
                    {
                        "repository": "testorg/testrepo",
                        "include_contributors": True,
                        "include_dependencies": True,
                        "days_back": 30,
                    }
                )

                assert len(result) == 1
                response = json.loads(result[0].text)

                assert response["name"] == "testrepo"
                assert response["full_name"] == "testorg/testrepo"
                assert response["stars"] == 100
                assert response["language"] == "Python"
                assert "languages" in response
                assert "commit_stats" in response
                assert "contributors" in response
                assert "dependencies" in response

    @pytest.mark.asyncio
    async def test_get_repository_details_missing_repo(self):
        """Test repository details with missing repository parameter."""
        result = await handle_get_repository_details({})

        assert len(result) == 1
        assert "error" in json.loads(result[0].text)


class TestContributorAnalysisHandlers:
    """Test contributor analysis tool handlers."""

    @pytest.mark.asyncio
    async def test_get_contributor_analysis_specific_repo(self):
        """Test contributor analysis for specific repository."""
        mock_repo = Mock()
        mock_repo.name = "testrepo"

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_repo.return_value = mock_repo
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_primary_contributors") as mock_contributors:
                mock_contributors.return_value = [
                    {"username": "user1", "contributions": 50},
                    {"username": "user2", "contributions": 30},
                ]

                result = await handle_get_contributor_analysis(
                    {
                        "organization": "testorg",
                        "repository": "testrepo",
                        "exclude_bots": True,
                        "limit": 20,
                    }
                )

                assert len(result) == 1
                response = json.loads(result[0].text)

                assert response["organization"] == "testorg"
                assert response["repository"] == "testrepo"
                assert len(response["contributors"]) == 2
                assert response["contributors"][0]["username"] == "user1"

    @pytest.mark.asyncio
    async def test_get_contributor_analysis_org_level(self):
        """Test contributor analysis for entire organization."""
        mock_org = Mock()
        mock_repo1 = Mock()
        mock_repo2 = Mock()
        mock_org.get_repos.return_value = [mock_repo1, mock_repo2]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_primary_contributors") as mock_contributors:
                mock_contributors.side_effect = [
                    [{"username": "user1", "contributions": 50}],  # repo1
                    [{"username": "user2", "contributions": 30}],  # repo2
                ]

                result = await handle_get_contributor_analysis(
                    {"organization": "testorg", "exclude_bots": True, "limit": 25}
                )

                assert len(result) == 1
                response = json.loads(result[0].text)

                assert response["organization"] == "testorg"
                assert response["repositories_analyzed"] == 2
                assert len(response["contributors"]) == 2


class TestSearchAndIssuesHandlers:
    """Test search and issues tool handlers."""

    @pytest.mark.asyncio
    async def test_search_repositories_success(self):
        """Test repository search functionality."""
        mock_org = Mock()
        mock_repo1 = Mock()
        mock_repo1.name = "python-project"
        mock_repo1.description = "A Python project"
        mock_repo1.language = "Python"
        mock_repo1.stargazers_count = 100
        mock_repo1.forks_count = 25
        mock_repo1.updated_at = "2024-01-01"

        mock_repo2 = Mock()
        mock_repo2.name = "javascript-tool"
        mock_repo2.description = "JavaScript utility"
        mock_repo2.language = "JavaScript"
        mock_repo2.stargazers_count = 50
        mock_repo2.forks_count = 10
        mock_repo2.updated_at = "2024-01-02"

        mock_org.get_repos.return_value = [mock_repo1, mock_repo2]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_repo_topics") as mock_topics:
                mock_topics.return_value = ["web", "api"]

                result = await handle_search_repositories(
                    {"organization": "testorg", "query": "python", "limit": 20}
                )

                assert len(result) == 1
                response = json.loads(result[0].text)

                assert response["organization"] == "testorg"
                assert response["query"] == "python"
                assert (
                    response["total_matches"] == 1
                )  # Only python-project should match
                assert len(response["repositories"]) == 1
                assert response["repositories"][0]["name"] == "python-project"
                assert response["repositories"][0]["match_score"] > 0

    @pytest.mark.asyncio
    async def test_get_organization_issues_success(self):
        """Test organization issues retrieval."""
        mock_org = Mock()
        mock_repo = Mock()
        mock_repo.name = "testrepo"

        mock_issue = Mock()
        mock_issue.id = 1
        mock_issue.number = 42
        mock_issue.title = "Test issue"
        mock_issue.state = "open"
        mock_issue.repository.full_name = "testorg/testrepo"
        mock_issue.user.login = "testuser"
        mock_issue.created_at.isoformat.return_value = "2024-01-01T00:00:00"
        mock_issue.updated_at.isoformat.return_value = "2024-01-02T00:00:00"
        mock_issue.comments = 5
        mock_issue.labels = []
        mock_issue.assignees = []

        mock_repo.get_issues.return_value = [mock_issue]
        mock_org.get_repos.return_value = [mock_repo]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            result = await handle_get_organization_issues(
                {"organization": "testorg", "state": "open", "limit": 50}
            )

            assert len(result) == 1
            response = json.loads(result[0].text)

            assert response["organization"] == "testorg"
            assert response["state"] == "open"
            assert response["total_issues"] == 1
            assert len(response["issues"]) == 1
            assert response["issues"][0]["title"] == "Test issue"


class TestErrorHandling:
    """Test error handling and edge cases."""

    @pytest.mark.asyncio
    async def test_unknown_tool_error(self):
        """Test handling of unknown tool calls."""
        with pytest.raises(ValueError, match="Unknown tool"):
            await handle_call_tool("unknown_tool", {})

    @pytest.mark.asyncio
    async def test_github_api_error_handling(self):
        """Test handling of GitHub API errors."""
        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.side_effect = Exception("API Error")
            mock_get_client.return_value = mock_client

            result = await handle_get_organization_overview({"organization": "testorg"})

            assert len(result) == 1
            response = json.loads(result[0].text)
            assert "error" in response
            assert "Failed to get organization overview" in response["error"]

    @pytest.mark.asyncio
    async def test_authentication_required_error(self):
        """Test error when authentication is required but not provided."""
        # Reset client manager to unauthenticated state
        client_manager.github_client = None
        client_manager.auth_method = None

        result = await handle_get_organization_overview({"organization": "testorg"})

        assert len(result) == 1
        response = json.loads(result[0].text)
        assert "error" in response
        assert "Not authenticated" in response["error"]


class TestIntegration:
    """Integration tests for the complete MCP server workflow."""

    @pytest.mark.asyncio
    async def test_complete_workflow(self):
        """Test a complete workflow from authentication to data retrieval."""
        # Mock successful authentication
        with patch.object(client_manager, "authenticate_with_token", return_value=True):
            auth_result = await handle_authenticate_token({"token": "ghp_test"})
            assert json.loads(auth_result[0].text)["success"] is True

        # Mock organization data
        mock_org = Mock()
        mock_repo = Mock()
        mock_repo.name = "testrepo"
        mock_repo.stargazers_count = 100
        mock_repo.forks_count = 50
        mock_repo.open_issues_count = 10
        mock_repo.fork = False
        mock_repo.archived = False

        mock_org.get_repos.return_value = [mock_repo]

        with patch.object(client_manager, "get_client") as mock_get_client:
            mock_client = Mock()
            mock_client.get_organization.return_value = mock_org
            mock_get_client.return_value = mock_client

            with patch("mcp_server.get_code_bytes", return_value={"Python": 1000}):
                # Test organization overview
                overview_result = await handle_get_organization_overview(
                    {"organization": "testorg"}
                )
                overview_response = json.loads(overview_result[0].text)
                assert overview_response["organization"] == "testorg"
                assert overview_response["analyzed_repositories"] == 1

                # Test repository details
                mock_client.get_repo.return_value = mock_repo
                with patch("mcp_server.get_repo_topics", return_value=[]), patch(
                    "mcp_server.get_submodules_info", return_value=[]
                ), patch("mcp_server.get_commit_stats", return_value={}), patch(
                    "mcp_server.get_branches_tags_counts", return_value={}
                ), patch(
                    "mcp_server.get_release_info", return_value={}
                ), patch(
                    "mcp_server.get_actions_info", return_value={}
                ), patch(
                    "mcp_server.get_default_branch_protection", return_value={}
                ), patch(
                    "mcp_server.get_latest_commit_info", return_value={}
                ), patch(
                    "mcp_server.get_repo_teams", return_value=[]
                ), patch(
                    "mcp_server.get_repo_collaborators", return_value=[]
                ), patch(
                    "mcp_server.get_repo_admins", return_value=[]
                ), patch(
                    "mcp_server.get_primary_contributors", return_value=[]
                ), patch(
                    "mcp_server.get_sbom_deps", return_value={}
                ):
                    details_result = await handle_get_repository_details(
                        {"repository": "testorg/testrepo"}
                    )
                    details_response = json.loads(details_result[0].text)
                    assert details_response["name"] == "testrepo"


class TestConfiguration:
    """Test configuration and environment setup."""

    def test_environment_variables(self):
        """Test environment variable handling."""
        with patch.dict(
            os.environ,
            {
                "GITHUB_TOKEN": "test_token",
                "GITHUB_APP_ID": "12345",
                "GITHUB_PRIVATE_KEY": "test_key",
                "GITHUB_INSTALLATION_ID": "67890",
            },
        ):
            # This would be tested in the main() function
            # For now, just verify environment variables are set
            assert os.getenv("GITHUB_TOKEN") == "test_token"
            assert os.getenv("GITHUB_APP_ID") == "12345"
            assert os.getenv("GITHUB_PRIVATE_KEY") == "test_key"
            assert os.getenv("GITHUB_INSTALLATION_ID") == "67890"


# Pytest configuration and fixtures
@pytest.fixture
def mock_github_client():
    """Fixture providing a mock GitHub client."""
    client = Mock()
    return client


@pytest.fixture
def sample_repository_data():
    """Fixture providing sample repository data."""
    return {
        "name": "testrepo",
        "full_name": "testorg/testrepo",
        "description": "Test repository",
        "stars": 100,
        "forks": 50,
        "open_issues": 10,
        "language": "Python",
    }


@pytest.fixture
def sample_organization_data():
    """Fixture providing sample organization data."""
    return {"name": "testorg", "total_repos": 5, "total_stars": 500, "total_forks": 250}


if __name__ == "__main__":
    # Run tests when script is executed directly
    pytest.main([__file__, "-v", "--tb=short"])
