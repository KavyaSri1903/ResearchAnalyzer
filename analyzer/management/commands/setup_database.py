import pymysql
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings
from django.db import connection

class Command(BaseCommand):
    help = 'Sets up the MySQL database, runs migrations, and verifies tables.'
    requires_system_checks = []

    def handle(self, *args, **options):
        self.stdout.write('========================================')
        self.stdout.write(' ResearchAnalyzer Database Setup')
        self.stdout.write('========================================\n')
        db_settings = settings.DATABASES['default']
        db_name = db_settings.get('NAME')
        db_user = db_settings.get('USER', 'root')
        db_password = db_settings.get('PASSWORD', '')
        db_host = db_settings.get('HOST', '127.0.0.1')
        db_port = int(db_settings.get('PORT', 3306))
        self.stdout.write('[1/4] Connecting to MySQL...')
        try:
            conn = pymysql.connect(host=db_host, user=db_user, passwd=db_password, port=db_port)
            self.stdout.write(self.style.SUCCESS('      [OK] MySQL connection successful\n'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'      [ERROR] Connection failed: {e}'))
            self.stdout.write('\nMake sure MySQL Server is running and credentials are correct in your environment variables.')
            return
        self.stdout.write('[2/4] Checking database...')
        cursor = conn.cursor()
        cursor.execute(f"SHOW DATABASES LIKE '{db_name}';")
        if cursor.fetchone():
            self.stdout.write(self.style.SUCCESS(f"      [OK] Database '{db_name}' already exists\n"))
        else:
            try:
                cursor.execute(f'CREATE DATABASE `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
                self.stdout.write(self.style.SUCCESS(f"      [OK] Database '{db_name}' created\n"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'      [ERROR] Failed to create database: {e}'))
                return
        conn.close()
        self.stdout.write('[3/4] Running Django migrations...')
        try:
            call_command('migrate', interactive=False)
            self.stdout.write(self.style.SUCCESS('      [OK] Migrations applied successfully\n'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'      [ERROR] Migration failed: {e}'))
            return
        self.stdout.write('[4/4] Verifying database...')
        expected_tables = ['auth_user', 'analyzer_researchanalysis', 'django_migrations', 'django_session']
        try:
            tables = connection.introspection.table_names()
            all_ok = True
            for table in expected_tables:
                if table in tables:
                    self.stdout.write(self.style.SUCCESS(f'      [OK] {table}'))
                else:
                    self.stdout.write(self.style.ERROR(f'      [ERROR] {table} (missing)'))
                    all_ok = False
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'      [ERROR] Failed to read tables: {e}'))
            all_ok = False
        self.stdout.write('\n========================================')
        if all_ok:
            self.stdout.write(self.style.SUCCESS(' Database setup completed successfully'))
        else:
            self.stdout.write(self.style.ERROR(' Database setup completed with missing tables'))
        self.stdout.write('========================================')