python --version
"""
Simple Test Script for SQL/Dashboard AI Agent
Skips the 6 test examples and goes straight to interactive mode
"""

import requests
import json
import sys


class SQLDashboardAgent:
    # Keywords for classification
    dashboard_keywords = [
        'dashboard', 'chart', 'graph', 'visualize', 'display', 'show',
        'overview', 'summary', 'monitor', 'track', 'analyze', 'trends',
        'total', 'average', 'percentage', 'compare', 'performance',
        'kpi', 'metrics', 'visual', 'pie', 'bar', 'line chart'
    ]
    
    sql_keywords = [
        'query', 'select', 'get', 'retrieve', 'fetch', 'extract',
        'find', 'search', 'where', 'filter', 'join', 'table',
        'database', 'records', 'rows', 'export', 'list of', 'all'
    ]
    
    def __init__(self, model_name=None):
        # Auto-detect available model if not specified
        if model_name is None:
            model_name = self.get_available_model()
        
        self.model_name = model_name
        self.ollama_url = "http://localhost:11434/api/generate"
        
        print(f"🤖 Using model: {self.model_name}")
    
    def get_available_model(self):
        """Get the first available Ollama model"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            models = response.json().get('models', [])
            
            if not models:
                print("❌ No Ollama models found!")
                print("\n📥 Please install a model first:")
                print("   Recommended: ollama run qwen2.5-coder:3b")
                print("   Or any other: ollama run llama2")
                sys.exit(1)
            
            # Prefer qwen2.5-coder if available, otherwise use first model
            for model in models:
                if 'qwen2.5-coder' in model['name'].lower():
                    return model['name']
            
            return models[0]['name']
            
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to Ollama!")
            print("\n📥 Please install and start Ollama:")
            print("   1. Download from: https://ollama.ai")
            print("   2. Install and run it")
            print("   3. Then run: ollama run qwen2.5-coder:3b")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Error checking Ollama models: {e}")
            sys.exit(1)
        
    def classify_request(self, user_input):
        """Classify if user wants SQL or Dashboard"""
        
        # First, try keyword-based classification
        user_input_lower = user_input.lower()
        
        # Count keyword matches
        dashboard_matches = sum(1 for keyword in self.dashboard_keywords if keyword in user_input_lower)
        sql_matches = sum(1 for keyword in self.sql_keywords if keyword in user_input_lower)
        
        # If clear keyword preference, use that
        if dashboard_matches > sql_matches:
            print(f"🎯 Keyword-based classification: DASHBOARD (matches: {dashboard_matches})")
            return "DASHBOARD"
        elif sql_matches > dashboard_matches:
            print(f"🎯 Keyword-based classification: SQL (matches: {sql_matches})")
            return "SQL"
        
        # If no clear keyword match, use AI classification
        print("🤖 Using AI classification (no clear keyword match)")
        
        classification_prompt = f"""You are a classification agent. Analyze the user request and determine if they want:
1. SQL - A direct SQL query or data retrieval
2. DASHBOARD - A visual dashboard with charts, graphs, or visualizations

User request: "{user_input}"

Respond with ONLY one word: either "SQL" or "DASHBOARD"
"""
        
        payload = {
            "model": self.model_name,
            "prompt": classification_prompt,
            "stream": False
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload)
            result = response.json()
            classification = result['response'].strip().upper()
            
            if "SQL" in classification:
                return "SQL"
            elif "DASHBOARD" in classification:
                return "DASHBOARD"
            else:
                return "SQL"  # Default to SQL
                
        except Exception as e:
            print(f"Error classifying request: {e}")
            return "SQL"
    
    def generate_sql(self, user_input):
        """Generate SQL query based on user input"""
        
        sql_prompt = f"""You are a SQL expert. Generate a SQL query based on this request:

User request: "{user_input}"

Generate ONLY the SQL query, no explanations. Use standard SQL syntax.
"""
        
        payload = {
            "model": self.model_name,
            "prompt": sql_prompt,
            "stream": False
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload)
            result = response.json()
            return result['response'].strip()
        except Exception as e:
            print(f"Error generating SQL: {e}")
            return None
    
    def generate_dashboard_config(self, user_input):
        """Generate dashboard configuration based on user input"""
        
        dashboard_prompt = f"""You are a dashboard expert. Based on this request, generate a JSON configuration for a dashboard:

User request: "{user_input}"

Generate a JSON object with:
- title: Dashboard title
- charts: Array of chart objects with type (bar/line/pie), data_source, and metrics
- filters: Array of filter options
- layout: grid layout specification

Generate ONLY valid JSON, no explanations.
"""
        
        payload = {
            "model": self.model_name,
            "prompt": dashboard_prompt,
            "stream": False
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload)
            result = response.json()
            return result['response'].strip()
        except Exception as e:
            print(f"Error generating dashboard: {e}")
            return None
    
    def process_request(self, user_input):
        """Main method to process user request"""
        
        print(f"\n📝 User Request: {user_input}")
        print("=" * 60)
        
        # Classify the request
        request_type = self.classify_request(user_input)
        print(f"🔍 Classification: {request_type}")
        print("=" * 60)
        
        if request_type == "SQL":
            print("\n💾 Generating SQL Query...")
            sql_query = self.generate_sql(user_input)
            print(f"\n✅ SQL Query:\n{sql_query}")
            return {"type": "SQL", "output": sql_query}
            
        elif request_type == "DASHBOARD":
            print("\n📊 Generating Dashboard Configuration...")
            dashboard_config = self.generate_dashboard_config(user_input)
            print(f"\n✅ Dashboard Configuration:\n{dashboard_config}")
            return {"type": "DASHBOARD", "output": dashboard_config}


def main():
    """Main function to run the agent"""
    
    print("=" * 60)
    print("🤖 SQL vs Dashboard AI Agent - QUICK TEST")
    print("Using Qwen 2.5 Coder:3b Model")
    print("=" * 60)
    
    agent = SQLDashboardAgent()
    
    # Interactive mode (NO TEST EXAMPLES)
    print("\n" + "=" * 60)
    print("💬 Interactive Mode (type 'quit' to exit)")
    print("=" * 60)
    print("\nTry these examples:")
    print("  - Show me all active customers")
    print("  - Create a sales performance dashboard")
    print("  - Get orders from last week")
    print("=" * 60)
    
    while True:
        user_input = input("\n👤 Enter your request: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not user_input:
            continue
            
        agent.process_request(user_input)


if __name__ == "__main__":
    main()
