from .base import MockMCPServer
def make_mail_server() -> MockMCPServer: return MockMCPServer('ext_mail_mcp', required_key='MAIL_TOKEN')
