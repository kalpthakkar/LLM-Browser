import os
import shutil
import tempfile
from pathlib import Path

class FirefoxProfileManager:
    """
    Creates and manages Firefox profiles optimized for Tor + dynamic content (ChatGPT).
    """
    
    @staticmethod
    def create_tor_profile():
        """
        Create a temporary Firefox profile with optimized settings for Tor + ChatGPT.
        Returns the path to the profile directory.
        """
        profile_dir = tempfile.mkdtemp(prefix='firefox_tor_profile_')
        
        # Create prefs.js with optimized settings
        prefs_content = """user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("browser.rights.3.shown", true);
user_pref("datareporting.policy.dataSubmissionPolicyAcceptedVersion", 2);
user_pref("datareporting.policy.dataSubmissionPolicyNotifiedTime", "1");
user_pref("services.settings.server", "");
user_pref("services.settings.default_bucket", "");

// Enable service workers for ChatGPT
user_pref("dom.serviceWorkers.enabled", true);
user_pref("dom.serviceWorkers.interception.enabled", true);

// WebSocket and network settings
user_pref("network.websocket.enabled", true);
user_pref("network.http.keep-alive.timeout", 300);
user_pref("network.timeout.socket", 600);

// Disable checking for default browser
user_pref("browser.shell.checkDefaultBrowser", false);

// Disable telemetry and studies
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("experiments.enabled", false);
user_pref("experiments.manifest.uri", "");
user_pref("extensions.update.enabled", false);
user_pref("extensions.update.autoUpdateDefault", false);

// Disable first run tasks
user_pref("browser.startup.firstrunSkip", true);
user_pref("startup.homepage_override.mstone", "ignore");

// Allow JavaScript (critical for ChatGPT)
user_pref("javascript.enabled", true);

// Disable unnecessary features that may conflict with Tor
user_pref("dom.disable_beforeunload", false);
user_pref("browser.sessionstore.max_tabs_undo", 0);

// Improve performance
user_pref("browser.cache.memory.enable", true);
user_pref("browser.cache.memory.capacity", 65536);
user_pref("browser.sessionhistory.max_entries", 50);
"""
        
        prefs_file = os.path.join(profile_dir, 'prefs.js')
        with open(prefs_file, 'w') as f:
            f.write(prefs_content)
        
        print(f"Created Firefox profile at: {profile_dir}")
        return profile_dir
    
    @staticmethod
    def cleanup_profile(profile_dir):
        """
        Clean up the temporary Firefox profile.
        """
        try:
            shutil.rmtree(profile_dir)
            print(f"Cleaned up profile: {profile_dir}")
        except Exception as e:
            print(f"Error cleaning up profile: {e}")
