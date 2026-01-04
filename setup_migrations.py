"""
Create initial migration directories if they don't exist.
This ensures Django migrations can be properly tracked.
"""
import os

# Create migration directories
migration_dirs = [
    'app/shows/migrations',
    'app/ingestion/migrations',
]

for dir_path in migration_dirs:
    full_path = os.path.join(os.path.dirname(__file__), dir_path)
    os.makedirs(full_path, exist_ok=True)
    
    # Create __init__.py if it doesn't exist
    init_file = os.path.join(full_path, '__init__.py')
    if not os.path.exists(init_file):
        with open(init_file, 'w') as f:
            f.write('')
        print(f'Created {init_file}')
    else:
        print(f'Already exists: {init_file}')

print('✅ Migration directories ready')
