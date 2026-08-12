"""
Quick PostgreSQL Connection Test
Run this after setting up PostgreSQL to verify the connection works.
"""

import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get connection string from .env
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/news_bias_db')

print("Testing PostgreSQL connection...")
print(f"Connection string: {DATABASE_URL.replace(DATABASE_URL.split(':')[2].split('@')[0], '***')}")
print("-" * 60)

try:
    # Attempt connection
    conn = psycopg2.connect(DATABASE_URL)
    print("✅ Database connection successful!")
    
    # Get database version
    cur = conn.cursor()
    cur.execute("SELECT version();")
    version = cur.fetchone()
    print(f"\n📊 PostgreSQL version:")
    print(f"   {version[0][:80]}...")
    
    # Get database name
    cur.execute("SELECT current_database();")
    db_name = cur.fetchone()[0]
    print(f"\n🗄️  Connected to database: {db_name}")
    
    # Check if tables exist
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    tables = cur.fetchall()
    
    if tables:
        print(f"\n📋 Existing tables:")
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM {table[0]};")
            count = cur.fetchone()[0]
            print(f"   - {table[0]}: {count} rows")
    else:
        print("\n📋 No tables found (will be created on first backend startup)")
    
    cur.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ All checks passed! PostgreSQL is ready to use.")
    print("=" * 60)
    
except psycopg2.OperationalError as e:
    print("❌ Connection failed!")
    print(f"\nError: {e}")
    print("\n💡 Troubleshooting steps:")
    print("   1. Check if PostgreSQL is installed and running")
    print("   2. Verify the password in your .env file")
    print("   3. Ensure the database 'news_bias_db' exists")
    print("   4. Check if PostgreSQL service is running:")
    print("      Windows: sc query postgresql-x64-16")
    
except Exception as e:
    print(f"❌ Unexpected error: {e}")
