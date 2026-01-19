import sqlite3
import json
import os
from datetime import datetime
import hashlib
import requests
from typing import Dict, List, Optional

class CloudSync:
    """
    Cloud synchronization module for detective case management app.
    Handles syncing data across devices using a simple REST API approach.
    """
    
    def __init__(self, api_endpoint: str = None, api_key: str = None):
        self.api_endpoint = api_endpoint or os.getenv('DETECTIVE_API_ENDPOINT')
        self.api_key = api_key or os.getenv('DETECTIVE_API_KEY')
        self.local_db = 'detective_cases.db'
        self.sync_log_file = 'sync_log.json'
        
    def get_local_data_hash(self) -> str:
        """Generate hash of local database for change detection"""
        conn = sqlite3.connect(self.local_db)
        cursor = conn.cursor()
        
        # Get all data and create hash
        cursor.execute("SELECT * FROM cases ORDER BY id")
        cases_data = cursor.fetchall()
        
        cursor.execute("SELECT * FROM investigation_steps ORDER BY id")
        steps_data = cursor.fetchall()
        
        conn.close()
        
        combined_data = str(cases_data) + str(steps_data)
        return hashlib.md5(combined_data.encode()).hexdigest()
    
    def export_local_data(self) -> Dict:
        """Export all local data for cloud sync"""
        conn = sqlite3.connect(self.local_db)
        
        # Export cases
        cases_df = pd.read_sql_query("SELECT * FROM cases", conn)
        cases_data = cases_df.to_dict('records')
        
        # Export investigation steps
        steps_df = pd.read_sql_query("SELECT * FROM investigation_steps", conn)
        steps_data = steps_df.to_dict('records')
        
        conn.close()
        
        return {
            'cases': cases_data,
            'investigation_steps': steps_data,
            'last_sync': datetime.now().isoformat(),
            'data_hash': self.get_local_data_hash()
        }
    
    def import_cloud_data(self, cloud_data: Dict) -> bool:
        """Import data from cloud to local database"""
        try:
            conn = sqlite3.connect(self.local_db)
            cursor = conn.cursor()
            
            # Clear existing data (full sync approach)
            cursor.execute("DELETE FROM investigation_steps")
            cursor.execute("DELETE FROM cases")
            
            # Import cases
            for case in cloud_data.get('cases', []):
                cursor.execute('''
                    INSERT INTO cases (id, case_number, date_assigned, crime_location, crime_type, 
                                     felony_level, victim_info, suspect_info, witness_info, 
                                     reporting_officer, status, notes, evidence_log, investigation_plan,
                                     created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    case.get('id'), case.get('case_number'), case.get('date_assigned'),
                    case.get('crime_location'), case.get('crime_type'), case.get('felony_level'),
                    case.get('victim_info'), case.get('suspect_info'), case.get('witness_info'),
                    case.get('reporting_officer'), case.get('status'), case.get('notes'),
                    case.get('evidence_log'), case.get('investigation_plan'),
                    case.get('created_at'), case.get('updated_at')
                ))
            
            # Import investigation steps
            for step in cloud_data.get('investigation_steps', []):
                cursor.execute('''
                    INSERT INTO investigation_steps (id, case_id, step_description, priority, status,
                                                   assigned_date, due_date, completed_date, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    step.get('id'), step.get('case_id'), step.get('step_description'),
                    step.get('priority'), step.get('status'), step.get('assigned_date'),
                    step.get('due_date'), step.get('completed_date'), step.get('notes')
                ))
            
            conn.commit()
            conn.close()
            
            # Update sync log
            self.update_sync_log('import', True, f"Imported {len(cloud_data.get('cases', []))} cases")
            return True
            
        except Exception as e:
            self.update_sync_log('import', False, str(e))
            return False
    
    def sync_to_cloud(self) -> bool:
        """Upload local data to cloud"""
        if not self.api_endpoint or not self.api_key:
            self.update_sync_log('upload', False, "API endpoint or key not configured")
            return False
        
        try:
            local_data = self.export_local_data()
            
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                f"{self.api_endpoint}/sync/upload",
                json=local_data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                self.update_sync_log('upload', True, "Data uploaded successfully")
                return True
            else:
                self.update_sync_log('upload', False, f"Upload failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.update_sync_log('upload', False, str(e))
            return False
    
    def sync_from_cloud(self) -> bool:
        """Download data from cloud"""
        if not self.api_endpoint or not self.api_key:
            self.update_sync_log('download', False, "API endpoint or key not configured")
            return False
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.api_endpoint}/sync/download",
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                cloud_data = response.json()
                success = self.import_cloud_data(cloud_data)
                
                if success:
                    self.update_sync_log('download', True, "Data downloaded successfully")
                    return True
                else:
                    return False
            else:
                self.update_sync_log('download', False, f"Download failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.update_sync_log('download', False, str(e))
            return False
    
    def auto_sync(self) -> Dict[str, bool]:
        """Perform automatic bidirectional sync"""
        results = {
            'upload': False,
            'download': False,
            'conflicts': False
        }
        
        # First, try to upload local changes
        results['upload'] = self.sync_to_cloud()
        
        # Then, try to download cloud changes
        results['download'] = self.sync_from_cloud()
        
        return results
    
    def update_sync_log(self, operation: str, success: bool, message: str):
        """Update sync log file"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'success': success,
            'message': message
        }
        
        # Read existing log
        sync_log = []
        if os.path.exists(self.sync_log_file):
            try:
                with open(self.sync_log_file, 'r') as f:
                    sync_log = json.load(f)
            except:
                sync_log = []
        
        # Add new entry and keep only last 100 entries
        sync_log.append(log_entry)
        sync_log = sync_log[-100:]
        
        # Write back to file
        with open(self.sync_log_file, 'w') as f:
            json.dump(sync_log, f, indent=2)
    
    def get_sync_status(self) -> Dict:
        """Get current sync status and recent log entries"""
        status = {
            'last_sync': None,
            'sync_enabled': bool(self.api_endpoint and self.api_key),
            'recent_logs': []
        }
        
        if os.path.exists(self.sync_log_file):
            try:
                with open(self.sync_log_file, 'r') as f:
                    sync_log = json.load(f)
                    
                status['recent_logs'] = sync_log[-10:]  # Last 10 entries
                
                # Find last successful sync
                for entry in reversed(sync_log):
                    if entry['success'] and entry['operation'] in ['upload', 'download']:
                        status['last_sync'] = entry['timestamp']
                        break
                        
            except:
                pass
        
        return status

# Offline storage backup
class OfflineBackup:
    """Handle offline backups for when cloud sync is unavailable"""
    
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)
    
    def create_backup(self) -> str:
        """Create a local backup file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"detective_backup_{timestamp}.json"
        backup_path = os.path.join(self.backup_dir, backup_filename)
        
        # Export data
        sync = CloudSync()
        data = sync.export_local_data()
        
        # Save to file
        with open(backup_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        return backup_path
    
    def restore_backup(self, backup_path: str) -> bool:
        """Restore from a backup file"""
        try:
            with open(backup_path, 'r') as f:
                data = json.load(f)
            
            sync = CloudSync()
            return sync.import_cloud_data(data)
            
        except Exception as e:
            print(f"Restore failed: {e}")
            return False
    
    def list_backups(self) -> List[str]:
        """List available backup files"""
        backups = []
        for filename in os.listdir(self.backup_dir):
            if filename.startswith("detective_backup_") and filename.endswith(".json"):
                backups.append(os.path.join(self.backup_dir, filename))
        
        return sorted(backups, reverse=True)  # Most recent first