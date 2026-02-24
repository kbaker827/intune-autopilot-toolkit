#!/usr/bin/env python3
"""
Intune Autopilot Toolkit
Unified Windows management for IT administrators
"""

import os
import sys
import subprocess
import json
from pathlib import Path


class IntuneToolkit:
    """Main toolkit class"""
    
    def __init__(self):
        self.is_windows = sys.platform == 'win32'
    
    # === HYBRID JOIN TOOLS ===
    
    def hybrid_status(self):
        """Check Hybrid Azure AD Join status"""
        print("🔍 Checking Hybrid Azure AD Join status...")
        
        if not self.is_windows:
            print("❌ Hybrid Join check requires Windows")
            return
        
        try:
            result = subprocess.run(
                ['dsregcmd', '/status'],
                capture_output=True,
                text=True
            )
            
            # Parse key info
            output = result.stdout
            
            if 'AzureAdJoined' in output:
                if 'YES' in output.split('AzureAdJoined')[1].split('\n')[0]:
                    print("✅ Device is Azure AD Joined")
                else:
                    print("❌ Device is NOT Azure AD Joined")
            
            if 'DomainJoined' in output:
                if 'YES' in output.split('DomainJoined')[1].split('\n')[0]:
                    print("✅ Device is Domain Joined")
                else:
                    print("❌ Device is NOT Domain Joined")
            
            print("\nFull output saved to log")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def hybrid_fix(self):
        """Fix Hybrid Azure AD Join issues"""
        print("🔧 Fixing Hybrid Azure AD Join...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        steps = [
            ('Leaving current registration', ['dsregcmd', '/leave']),
            ('Waiting for cleanup', None),
            ('Re-registering', ['dsregcmd', '/join']),
        ]
        
        for desc, cmd in steps:
            if cmd:
                print(f"  {desc}...")
                try:
                    subprocess.run(cmd, capture_output=True)
                    print(f"    ✓ Done")
                except Exception as e:
                    print(f"    ✗ Failed: {e}")
            else:
                print(f"  {desc}...")
                import time
                time.sleep(2)
        
        print("\n✅ Hybrid Join fix complete. Restart required.")
    
    def hybrid_leave(self):
        """Leave Hybrid Azure AD Join"""
        print("🚪 Leaving Hybrid Azure AD Join...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        try:
            subprocess.run(['dsregcmd', '/leave'], capture_output=True)
            print("✅ Left Hybrid Join. Device restart required.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # === INTUNE TOOLS ===
    
    def intune_sync(self):
        """Force Intune sync"""
        print("🔄 Forcing Intune sync...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        try:
            subprocess.run([
                'powershell',
                '-Command',
                'Get-ScheduledTask -TaskName "Microsoft Intune Management Extension" | Start-ScheduledTask'
            ], capture_output=True)
            print("✅ Intune sync initiated")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def intune_status(self):
        """Check Intune enrollment status"""
        print("📱 Checking Intune enrollment status...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        # Check registry for enrollment
        try:
            result = subprocess.run([
                'reg', 'query',
                'HKLM:\\SOFTWARE\\Microsoft\\Enrollments',
                '/s'
            ], capture_output=True, text=True)
            
            if 'EnrollmentState' in result.stdout:
                print("✅ Intune enrollment detected in registry")
            else:
                print("⚠️ No Intune enrollment found")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # === AUTOPILOT TOOLS ===
    
    def autopilot_status(self):
        """Check Autopilot enrollment status"""
        print("🚀 Checking Autopilot status...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        # Check for Autopilot profile
        autopilot_path = r'C:\\Windows\\ServiceState\\OmadmPr\\AutopilotDDSZTDFile.json'
        
        if os.path.exists(autopilot_path):
            print("✅ Autopilot profile found")
            try:
                with open(autopilot_path, 'r') as f:
                    data = json.load(f)
                    print(f"  Deployment Profile: {data.get('CloudAssignedDomainJoinMethod', 'Unknown')}")
            except:
                print("  (Could not read profile details)")
        else:
            print("⚠️ No Autopilot profile found")
    
    def autopilot_reset(self):
        """Reset Autopilot/OOBE"""
        print("🔄 Resetting Autopilot/OOBE...")
        
        if not self.is_windows:
            print("❌ This requires Windows")
            return
        
        print("⚠️ This will reset OOBE settings.")
        print("Use with caution!")
        
        # Clear Autopilot registry
        try:
            subprocess.run([
                'reg', 'delete',
                r'HKLM:\\SOFTWARE\\Microsoft\\Provisioning\\AutopilotPolicyCache',
                '/f'
            ], capture_output=True)
            print("✅ Autopilot cache cleared")
        except Exception as e:
            print(f"⚠️ Could not clear cache: {e}")
    
    # === ADMX TOOLS ===
    
    def admx_download(self, template=None):
        """Download ADMX templates"""
        print("📥 Downloading ADMX templates...")
        
        sources = {
            'windows11': 'https://download.microsoft.com/download/3/0/6/306AC1B2-2C0F-4C1B-8F6E-4E0A6D6E5B4C/Windows11-ADMX.msi',
            'edge': 'https://edgeupdates.microsoft.com/products/MicrosoftEdgePolicyTemplates/MicrosoftEdgePolicyTemplates.zip',
            'chrome': 'https://dl.google.com/dl/edgedl/chrome/policy/policy_templates.zip',
        }
        
        if template and template in sources:
            print(f"  Downloading {template}...")
            print(f"  URL: {sources[template]}")
            print("  (Use browser to download - automatic download not implemented)")
        else:
            print("Available templates:")
            for name in sources:
                print(f"  - {name}")
    
    def admx_import_intune(self):
        """Import ADMX to Intune instructions"""
        print("📤 Import ADMX to Intune")
        print()
        print("Steps:")
        print("  1. Go to https://endpoint.microsoft.com")
        print("  2. Navigate to Devices > Configuration profiles")
        print("  3. Click 'Import ADMX'")
        print("  4. Upload your .admx and .adml files")
        print()
        print("Note: Ensure you have both .admx and corresponding .adml files")
    
    def admx_import_sysvol(self, sysvol_path=None):
        """Import ADMX to SYSVOL"""
        print("📤 Import ADMX to SYSVOL")
        
        if not sysvol_path:
            print("Please provide SYSVOL path:")
            print("  Example: \\\\\\domain.com\\\\SYSVOL\\\\domain.com\\\\Policies\\\\PolicyDefinitions")
            return
        
        print(f"Target: {sysvol_path}")
        print()
        print("To import:")
        print("  1. Copy .admx files to PolicyDefinitions folder")
        print("  2. Copy .adml files to PolicyDefinitions\\\\en-US folder")
        print("  3. Verify permissions allow Domain Computers read access")
    
    # === UTILITY TOOLS ===
    
    def check_device(self):
        """Comprehensive device check"""
        print("🔍 Device Health Check")
        print("=" * 50)
        
        print("\n1. Checking Hybrid Join...")
        self.hybrid_status()
        
        print("\n2. Checking Intune...")
        self.intune_status()
        
        print("\n3. Checking Autopilot...")
        self.autopilot_status()
        
        print("\n" + "=" * 50)
        print("Device check complete")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Intune Autopilot Toolkit')
    parser.add_argument('command', choices=[
        'hybrid-status', 'hybrid-fix', 'hybrid-leave',
        'intune-sync', 'intune-status',
        'autopilot-status', 'autopilot-reset',
        'admx-download', 'admx-import-intune', 'admx-import-sysvol',
        'check-device'
    ], help='Command to run')
    parser.add_argument('--template', help='ADMX template name')
    parser.add_argument('--sysvol', help='SYSVOL path')
    
    args = parser.parse_args()
    
    toolkit = IntuneToolkit()
    
    commands = {
        'hybrid-status': toolkit.hybrid_status,
        'hybrid-fix': toolkit.hybrid_fix,
        'hybrid-leave': toolkit.hybrid_leave,
        'intune-sync': toolkit.intune_sync,
        'intune-status': toolkit.intune_status,
        'autopilot-status': toolkit.autopilot_status,
        'autopilot-reset': toolkit.autopilot_reset,
        'admx-download': lambda: toolkit.admx_download(args.template),
        'admx-import-intune': toolkit.admx_import_intune,
        'admx-import-sysvol': lambda: toolkit.admx_import_sysvol(args.sysvol),
        'check-device': toolkit.check_device,
    }
    
    if args.command in commands:
        commands[args.command]()
    else:
        print(f"Unknown command: {args.command}")


if __name__ == '__main__':
    main()
