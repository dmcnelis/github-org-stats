# GitHub Organization Statistics MCP Server

A Model Context Protocol (MCP) server that exposes comprehensive GitHub organization analytics and intelligence through a standardized API interface.

## 🚀 Key Features

### Advanced Analytics (Beyond Standard GitHub API)
- **Aggregated Organization Statistics**: Total stars, forks, issues across all repos
- **Contributor Intelligence**: Bot-filtered contributor analysis with cross-repository tracking
- **Code Quality Insights**: Dependency analysis, security metrics, branch protection
- **Language Intelligence**: Sanitized language names (C# → CSharp) for data compatibility
- **Multi-Organization Support**: Analyze multiple orgs in single requests
- **Business Intelligence**: Trend analysis, activity metrics, repository health scoring

### Authentication Methods
- Personal Access Token authentication
- GitHub App authentication (recommended for enterprise)
- Environment variable auto-authentication

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/zoharbabin/github-org-stats.git
cd github-org-stats

# Install dependencies
pip install -e .
pip install mcp

# Verify installation
python mcp_server.py --help
```

## 🔧 Configuration

### Environment Variables (Optional)
```bash
# Personal Access Token
export GITHUB_TOKEN="ghp_your_token_here"

# GitHub App (recommended for organizations)
export GITHUB_APP_ID="12345"
export GITHUB_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\n..."
export GITHUB_INSTALLATION_ID="67890"
```

### MCP Client Configuration
Add to your MCP client configuration (e.g., Claude Desktop):

```json
{
  "mcpServers": {
    "github-org-stats": {
      "command": "python",
      "args": ["{PATH_TO_GITHUB_ORG_STATS}/github-org-stats/mcp_server.py"],
      "env": {
        "GITHUB_TOKEN": "ghp_your_token_here"
      }
    }
  }
}
```

## 🛠️ Available Tools

### Authentication
- `authenticate_token` - Authenticate with personal access token
- `authenticate_app` - Authenticate with GitHub App

### Organization Analytics
- `get_organization_overview` - Complete organization statistics
- `get_organization_issues` - Issues across organization repositories
- `get_language_statistics` - Language distribution analysis
- `search_repositories` - Search within organization

### Repository Intelligence
- `get_repository_details` - Comprehensive repository analysis
- `get_contributor_analysis` - Advanced contributor insights

## 📊 Usage Examples

### Basic Organization Overview
```python
# Get organization statistics
{
  "tool": "get_organization_overview",
  "arguments": {
    "organization": "microsoft",
    "max_repos": 50,
    "include_forks": false,
    "include_archived": false
  }
}
```

**Response includes:**
- Total repositories analyzed
- Aggregated stars, forks, issues
- Language distribution across organization
- Repository summaries with key metrics

### Advanced Repository Analysis
```python
# Deep repository analysis
{
  "tool": "get_repository_details",
  "arguments": {
    "repository": "microsoft/vscode",
    "include_contributors": true,
    "include_dependencies": true,
    "days_back": 90
  }
}
```

**Response includes:**
- Basic repository metadata
- Language statistics and commit activity
- Contributors with bot filtering
- Dependencies and security insights
- GitHub Actions and branch protection
- Teams and collaborator information

### Contributor Intelligence
```python
# Organization-wide contributor analysis
{
  "tool": "get_contributor_analysis",
  "arguments": {
    "organization": "facebook",
    "exclude_bots": true,
    "limit": 25
  }
}
```

**Response includes:**
- Contributors across all repositories
- Contribution counts and repository involvement
- Bot account filtering (configurable patterns)

### Language Analysis
```python
# Multi-repository language statistics
{
  "tool": "get_language_statistics",
  "arguments": {
    "organization": "google"
  }
}
```

**Response includes:**
- Organization-wide language distribution
- Per-repository language breakdown
- Primary language identification

## 🔍 What Makes This Different?

### vs Standard GitHub MCP
| Feature | Standard GitHub MCP | GitHub Org Stats MCP |
|---------|-------------------|---------------------|
| **Organization Aggregates** | ❌ Manual calculation | ✅ Pre-aggregated |
| **Bot Filtering** | ❌ Raw data only | ✅ Intelligent filtering |
| **Dependency Analysis** | ❌ Not available | ✅ Package.json, requirements.txt, etc. |
| **Security Insights** | ❌ Basic permissions | ✅ Branch protection, admin detection |
| **Language Sanitization** | ❌ Raw names | ✅ Excel-compatible (C# → CSharp) |
| **Rate Limit Management** | ❌ Per-call | ✅ Intelligent batching |
| **Multi-Org Analysis** | ❌ Single org | ✅ Multiple organizations |

### vs Direct GitHub API
- **50+ API calls** → **1 optimized call**
- **Raw data processing** → **Business intelligence**
- **Manual error handling** → **Robust error recovery**
- **Rate limit concerns** → **Automatic management**

## 🎯 Use Cases

### Engineering Leadership
- Track repository health across organization
- Identify top contributors and engagement trends
- Monitor language adoption and technology stack
- Assess security posture and branch protection

### DevOps & Platform Teams
- Analyze GitHub Actions usage and workflows
- Monitor dependency management and updates
- Track repository activity and maintenance needs
- Identify automation opportunities

### Product Management
- Understand contributor distribution and team involvement
- Track issue resolution patterns
- Monitor repository growth and engagement
- Assess technology adoption trends

## 🧪 Testing

### Running Tests

#### **Option 1: Custom Test Runner (Recommended)**
```bash
# Install test dependencies
python run_mcp_tests.py --install-deps

# Run all tests
python run_mcp_tests.py

# Run specific test categories
python run_mcp_tests.py --unit          # Unit tests only
python run_mcp_tests.py --integration   # Integration tests only
python run_mcp_tests.py --auth          # Authentication tests only

# Run with coverage report
python run_mcp_tests.py --coverage
```

#### **Option 2: Standard Pytest Commands**
```bash
# Install dependencies manually
pip install pytest pytest-asyncio pytest-cov pytest-mock

# Run all tests
pytest tests/test_mcp_server.py -v

# Use pytest.ini aliases (if supported)
pytest unit          # Unit tests only
pytest integration   # Integration tests only
pytest auth          # Authentication tests only
pytest coverage      # With coverage report
```

#### **Option 3: Direct Pytest with Markers**
```bash
# Run specific test categories
pytest tests/test_mcp_server.py -m "unit" -v
pytest tests/test_mcp_server.py -m "integration" -v
pytest tests/test_mcp_server.py -m "auth" -v

# Exclude certain categories
pytest tests/test_mcp_server.py -m "not slow" -v
```

### Test Coverage

The test suite covers:

- **Authentication Methods**: Token and GitHub App authentication
- **Organization Analytics**: Overview, issues, language statistics, search
- **Repository Intelligence**: Detailed repository analysis, contributor insights
- **Error Handling**: API failures, authentication errors, edge cases
- **Integration**: End-to-end workflows
- **Configuration**: Environment variables and setup

### Test Structure

```
tests/
├── test_mcp_server.py          # Main MCP server test suite
├── test_github_org_stats.py    # Original tool tests
├── test_language_sanitization.py # Language name handling tests
└── pytest.ini                 # Pytest configuration
```

### Mock Strategy

Tests use comprehensive mocking to:
- Avoid actual GitHub API calls
- Test error conditions and edge cases
- Ensure deterministic results
- Run quickly without network dependencies

### Continuous Integration

#### **Main Workflow** (`.github/workflows/test-and-publish.yml`)
- Tests both original and MCP server functionality
- Runs on Python 3.8-3.12 matrix
- Includes MCP server tests with coverage

#### **MCP-Specific Workflow** (`.github/workflows/mcp-server-tests.yml`)
- **Dedicated MCP server testing** with advanced features:
  - Unit, integration, and auth test separation
  - MCP compatibility validation
  - Security scanning with Bandit
  - Coverage artifact uploads
- **Path-based triggers** - Only runs when MCP files change
- **Python 3.9+ matrix** - MCP requires modern Python

```yaml
# Example MCP-specific workflow triggers
on:
  push:
    paths:
      - 'mcp_server.py'
      - 'tests/test_mcp_server.py'
      - 'run_mcp_tests.py'
```

#### **Workflow Features**
- ✅ **Dependency caching** - Faster CI runs
- ✅ **Parallel testing** - Multiple Python versions
- ✅ **Coverage uploads** - HTML and XML reports
- ✅ **Security scanning** - Bandit integration
- ✅ **Artifact retention** - 30-day storage
- ✅ **Graceful failures** - MCP optional dependency handling

## 🔒 Security & Permissions

### Required GitHub Permissions
**Personal Access Token:**
- `repo` - Full repository access
- `read:org` - Organization read access
- `read:user` - User profile data

**GitHub App (Recommended):**
- Repository permissions: Contents, Issues, Metadata, Pull requests, Actions (Read)
- Organization permissions: Members, Administration (Read)

### Data Privacy
- No data storage or persistence
- All processing in-memory
- Respect repository visibility permissions
- Bot detection patterns configurable

## 🛠️ Development

### Running Locally
```bash
# Start the MCP server
python mcp_server.py

# Test with MCP client
mcp call github-org-stats authenticate_token --token "ghp_your_token"
mcp call github-org-stats get_organization_overview --organization "microsoft"
```

### Extending Functionality
The server is built on the existing `github_org_stats.py` foundation. Add new tools by:

1. Define tool schema in `handle_list_tools()`
2. Implement handler in `handle_call_tool()`
3. Leverage existing functions from `github_org_stats.py`

### Debugging
```bash
# Enable debug logging
LOG_LEVEL=DEBUG python mcp_server.py

# Test authentication
python -c "from mcp_server import client_manager; print(client_manager.authenticate_with_token('token'))"
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 🆘 Support

- **Issues**: Report bugs via GitHub Issues
- **Documentation**: This README and code comments
- **Examples**: See `examples/` directory for sample configurations

---

**Built on top of the comprehensive github-org-stats tool by Zohar Babin**
