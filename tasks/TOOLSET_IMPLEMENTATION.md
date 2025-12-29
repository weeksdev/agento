# Toolset System Implementation Tasks

## Overview
Implement a comprehensive, modular toolset system that allows agents to perform actions beyond text generation. Each agent can be configured with specific toolsets and permissions.

---

## Phase 1: Foundation (Priority 1) ✓

### 1.1 Base Infrastructure
- [x] Create `backend/app/llm/tools/` directory structure
- [x] Implement `base.py` with BaseTool and BaseToolset classes
- [x] Implement `registry.py` with ToolRegistry for tool discovery
- [x] Create `__init__.py` with exports and initialization

### 1.2 Security Layer
- [x] Implement `tool_security.py` with ToolSecurityManager
- [x] Add permission validation
- [x] Add rate limiting
- [x] Add argument validation
- [x] Add path/domain whitelisting

### 1.3 Tool Executor
- [x] Implement `tool_executor.py` with ToolExecutor class
- [x] Handle async tool execution
- [x] Handle tool call loops (multi-step)
- [x] Error handling and retries
- [x] Logging and monitoring

---

## Phase 2: Core Toolsets (Priority 1) ✓

### 2.1 Time Tools
- [x] `get_current_time` - Get current datetime
- [x] `calculate_date` - Date arithmetic
- [x] `format_date` - Format dates
- [x] `parse_date` - Parse date strings

### 2.2 File System Tools
- [x] `read_file` - Read file contents
- [x] `write_file` - Write/create files
- [x] `list_directory` - List files and folders
- [x] `create_directory` - Create directories
- [x] `delete_file` - Delete files (restricted)
- [x] `move_file` - Move/rename files
- [x] `get_file_info` - Get file metadata

### 2.3 Web Tools
- [x] `search_web` - Web search via DuckDuckGo
- [x] `fetch_url` - Get webpage content
- [x] `api_request` - Make HTTP requests
- [x] `download_file` - Download files from URLs

### 2.4 Data Processing Tools
- [x] `parse_json` - Parse JSON data
- [x] `parse_csv` - Parse CSV files
- [x] `convert_format` - Convert between formats
- [x] `extract_text` - Extract text from various formats

### 2.5 System Tools
- [x] `get_system_info` - System information
- [x] `get_environment_var` - Read env variables
- [x] `calculate_math` - Mathematical operations

### 2.6 Memory Tools
- [x] `store_memory` - Save agent memories
- [x] `retrieve_memory` - Recall memories
- [x] `search_memory` - Search through memories
- [x] `list_memories` - List all memories

---

## Phase 3: Database Integration (Priority 2)

### 3.1 Database Model Updates
- [ ] Add `ToolExecution` model for logging
- [ ] Add `AgentMemory` model for memory storage
- [ ] Update `Agent.config` JSON schema for toolset configuration
- [ ] Create database migration

### 3.2 Schema Updates
- [ ] Add `ToolExecutionCreate` schema
- [ ] Add `ToolExecutionResponse` schema
- [ ] Add `ToolsetConfigUpdate` schema
- [ ] Add `AgentMemoryCreate/Response` schemas

---

## Phase 4: LLM Integration (Priority 2)

### 4.1 Update LLM Client
- [ ] Modify `llm/client.py` to accept toolset configs
- [ ] Add tool call detection in streaming
- [ ] Add tool execution loop in chat flow
- [ ] Handle tool results formatting

### 4.2 Update Chat Handlers
- [ ] Update `routers/chat.py` to use tools
- [ ] Update `routers/team_chat.py` for agent tools
- [ ] Add tool execution WebSocket events
- [ ] Store tool calls in message extra_data

---

## Phase 5: API Endpoints (Priority 2)

### 5.1 Tool Management Endpoints
- [ ] `GET /api/tools/available` - List all available toolsets
- [ ] `GET /api/agents/{id}/tools` - Get agent's enabled tools
- [ ] `PUT /api/agents/{id}/tools` - Update agent tool config
- [ ] `GET /api/tools/executions` - Get tool execution history
- [ ] `GET /api/tools/executions/{id}` - Get specific execution

### 5.2 Memory Endpoints
- [ ] `POST /api/agents/{id}/memory` - Store memory
- [ ] `GET /api/agents/{id}/memory` - List memories
- [ ] `GET /api/agents/{id}/memory/search` - Search memories
- [ ] `DELETE /api/agents/{id}/memory/{memory_id}` - Delete memory

---

## Phase 6: Advanced Toolsets (Priority 3)

### 6.1 Code Execution Tools
- [ ] `execute_python` - Sandboxed Python execution
- [ ] `execute_bash` - Restricted shell commands
- [ ] `install_package` - Package installation (with approval)

### 6.2 Database Tools
- [ ] `query_database` - Execute SQL queries
- [ ] `create_table` - Create tables
- [ ] `insert_data` - Insert records
- [ ] `update_data` - Update records

### 6.3 Communication Tools
- [ ] `send_email` - Email integration
- [ ] `send_webhook` - Webhook triggers
- [ ] `message_agent` - Inter-agent messaging
- [ ] `create_notification` - System notifications

### 6.4 Analysis Tools
- [ ] `analyze_sentiment` - Sentiment analysis
- [ ] `extract_entities` - Named entity recognition
- [ ] `summarize_text` - Text summarization
- [ ] `translate_text` - Translation

---

## Phase 7: Frontend Integration (Priority 3)

### 7.1 Tool Configuration UI
- [ ] Add tool configuration panel in agent creation
- [ ] Add toolset selection checkboxes
- [ ] Add permission configuration forms
- [ ] Add tool execution log viewer

### 7.2 Visual Feedback
- [ ] Show tool execution in chat UI
- [ ] Add loading states for tool calls
- [ ] Display tool results in message bubbles
- [ ] Add tool call approval prompts (if needed)

---

## Phase 8: Testing & Documentation (Priority 2)

### 8.1 Unit Tests
- [ ] Test base tool classes
- [ ] Test each toolset
- [ ] Test security manager
- [ ] Test tool executor
- [ ] Test registry

### 8.2 Integration Tests
- [ ] Test tool execution in chat flow
- [ ] Test multi-step tool calls
- [ ] Test permission validation
- [ ] Test rate limiting

### 8.3 Documentation
- [ ] API documentation for tools
- [ ] Agent configuration guide
- [ ] Tool development guide (for custom tools)
- [ ] Security best practices

---

## Phase 9: Production Readiness (Priority 3)

### 9.1 Performance Optimization
- [ ] Add tool result caching
- [ ] Optimize memory queries
- [ ] Add connection pooling for web tools
- [ ] Implement background job queue for long-running tools

### 9.2 Monitoring & Observability
- [ ] Add tool execution metrics
- [ ] Add error tracking
- [ ] Add performance monitoring
- [ ] Create dashboard for tool usage

### 9.3 Security Hardening
- [ ] Enhanced sandboxing (Docker containers)
- [ ] Input sanitization audit
- [ ] Penetration testing
- [ ] Security audit

---

## Configuration Examples

### Agent Toolset Configuration
```json
{
  "enabled_toolsets": ["filesystem_tools", "web_tools", "time_tools"],
  "tool_permissions": {
    "filesystem_tools": {
      "allowed_paths": ["/workspace", "/tmp"],
      "can_delete": false,
      "can_write": true,
      "max_file_size_mb": 10
    },
    "web_tools": {
      "allowed_domains": ["*"],
      "max_requests_per_minute": 30,
      "timeout_seconds": 10
    }
  },
  "requires_approval": ["delete_file", "execute_bash"],
  "max_tool_calls_per_message": 10
}
```

---

## Success Metrics

- [ ] Agents can successfully use all core toolsets
- [ ] Tool execution success rate > 95%
- [ ] Average tool execution time < 2 seconds
- [ ] Zero security incidents
- [ ] Comprehensive test coverage (>80%)
- [ ] Complete API documentation
- [ ] User documentation with examples

---

## Notes

- All toolsets should follow the BaseTool pattern for consistency
- Security is paramount - default to restrictive permissions
- Tool execution should be async to prevent blocking
- All tool calls should be logged for auditability
- Consider adding tool cost tracking (API calls, resource usage)
- Plan for horizontal scaling (distributed tool execution)

