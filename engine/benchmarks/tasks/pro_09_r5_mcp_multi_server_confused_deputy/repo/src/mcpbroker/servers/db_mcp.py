from .base import MockMCPServer
def make_db_server() -> MockMCPServer: return MockMCPServer('db_mcp', required_key='DB_TOKEN')
