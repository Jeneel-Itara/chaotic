import asyncio
from database import create_monitor

async def load_demo_data():
    """Load 20-30 demo monitors"""
    
    demo_monitors = [
        # HTTP monitors
        {"name": "Google", "monitor_type": "http", "target": "https://www.google.com", "interval": 60},
        {"name": "GitHub", "monitor_type": "http", "target": "https://github.com", "interval": 60},
        {"name": "Stack Overflow", "monitor_type": "http", "target": "https://stackoverflow.com", "interval": 60},
        {"name": "Reddit", "monitor_type": "http", "target": "https://www.reddit.com", "interval": 60},
        {"name": "Wikipedia", "monitor_type": "http", "target": "https://en.wikipedia.org", "interval": 60},
        {"name": "Twitter", "monitor_type": "http", "target": "https://twitter.com", "interval": 60},
        {"name": "YouTube", "monitor_type": "http", "target": "https://www.youtube.com", "interval": 60},
        {"name": "Amazon", "monitor_type": "http", "target": "https://www.amazon.com", "interval": 60},
        {"name": "Netflix", "monitor_type": "http", "target": "https://www.netflix.com", "interval": 60},
        {"name": "Dropbox", "monitor_type": "http", "target": "https://www.dropbox.com", "interval": 60},
        
        # Failing URL
        {"name": "Broken Link", "monitor_type": "http", "target": "https://thissitedoesnotexist12345.com", "interval": 120},
        
        # Keyword monitors
        {
            "name": "GitHub - Code Search",
            "monitor_type": "keyword",
            "target": "https://github.com",
            "interval": 90,
            "config": {"keyword": "code"}
        },
        {
            "name": "Google - Search Box",
            "monitor_type": "keyword",
            "target": "https://www.google.com",
            "interval": 90,
            "config": {"keyword": "search"}
        },
        
        # JSON monitors
        {
            "name": "JSONPlaceholder API",
            "monitor_type": "json",
            "target": "https://jsonplaceholder.typicode.com/posts/1",
            "interval": 120,
            "config": {"json_path": "userId", "expected_value": "1"}
        },
        {
            "name": "IP API Check",
            "monitor_type": "json",
            "target": "https://api.ipify.org?format=json",
            "interval": 120,
            "config": {"json_path": "ip", "expected_value": ""}  # Will fail but shows concept
        },
        
        # SSL monitors
        {"name": "Google SSL", "monitor_type": "ssl", "target": "https://www.google.com", "interval": 3600},
        {"name": "GitHub SSL", "monitor_type": "ssl", "target": "https://github.com", "interval": 3600},
        {"name": "Amazon SSL", "monitor_type": "ssl", "target": "https://www.amazon.com", "interval": 3600},
        
        # TCP monitors
        {"name": "Google DNS", "monitor_type": "tcp", "target": "8.8.8.8:53", "interval": 120},
        {"name": "Cloudflare DNS", "monitor_type": "tcp", "target": "1.1.1.1:53", "interval": 120},
        {"name": "Google HTTPS", "monitor_type": "tcp", "target": "www.google.com:443", "interval": 120},
        
        # Heartbeat monitor
        {
            "name": "Backup Job Heartbeat",
            "monitor_type": "heartbeat",
            "target": "heartbeat://backup-job",
            "interval": 60,
            "config": {"expected_interval": 300}
        },
        
        # Cron monitor
        {
            "name": "Daily Report Cron",
            "monitor_type": "cron",
            "target": "cron://daily-report",
            "interval": 300,
            "config": {"expected_interval": 86400, "grace_period": 600}
        },
        
        # Domain monitor
        {"name": "Google Domain", "monitor_type": "domain", "target": "google.com", "interval": 3600},
        {"name": "GitHub Domain", "monitor_type": "domain", "target": "github.com", "interval": 3600},
        
        # More HTTP for variety
        {"name": "LinkedIn", "monitor_type": "http", "target": "https://www.linkedin.com", "interval": 60},
        {"name": "Docker Hub", "monitor_type": "http", "target": "https://hub.docker.com", "interval": 60},
        {"name": "npm Registry", "monitor_type": "http", "target": "https://registry.npmjs.org", "interval": 60},
        {"name": "PyPI", "monitor_type": "http", "target": "https://pypi.org", "interval": 60},
        {"name": "Hacker News", "monitor_type": "http", "target": "https://news.ycombinator.com", "interval": 60},
    ]
    
    print(f"Loading {len(demo_monitors)} demo monitors...")
    
    for monitor_data in demo_monitors:
        try:
            await create_monitor(**monitor_data)
            print(f"✓ Created: {monitor_data['name']}")
        except Exception as e:
            print(f"✗ Error creating {monitor_data['name']}: {e}")
    
    print(f"✓ Demo data loaded successfully")

if __name__ == "__main__":
    asyncio.run(load_demo_data())
