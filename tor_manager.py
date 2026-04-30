import os
import subprocess
import time
from pathlib import Path
from stem import Signal
from stem.control import Controller
from dotenv import load_dotenv

load_dotenv()  # Load .env file

class TorManager:
    """
    Manages Tor daemon lifecycle and identity changes.
    """
    def __init__(self, tor_path=None):
        """
        Initialize TorManager.

        :param tor_path: Path to tor.exe. If None, reads from TOR_PATH env var.
        """
        self.tor_path = tor_path or os.getenv('TOR_PATH')
        if not self.tor_path:
            raise ValueError("TOR_PATH environment variable not set. Please set it in .env file.")
        
        # Convert to Path object and resolve the path
        self.tor_path = str(Path(self.tor_path).resolve())
        
        # Verify file exists
        if not os.path.exists(self.tor_path):
            raise FileNotFoundError(f"Tor executable not found at: {self.tor_path}\nPlease verify the TOR_PATH in .env file.")
        
        print(f"Tor path: {self.tor_path}")
        self.process = None
        self.controller = None

    def start_tor(self):
        """
        Start the Tor daemon with control port enabled.
        """
        try:
            print("Starting Tor daemon...")
            self.process = subprocess.Popen(
                [self.tor_path, '--controlport', '9051', '--socksport', '9050', '--cookieauthentication', '1'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print("Waiting for Tor to bootstrap (this may take 20-40 seconds)...")
            
            # Wait for Tor to bootstrap with better detection
            import time
            start_time = time.time()
            max_wait = 40  # seconds
            
            while time.time() - start_time < max_wait:
                try:
                    # Try to connect to control port
                    self.controller = Controller.from_port(port=9051)
                    self.controller.authenticate()
                    
                    # Check if Tor has bootstrapped
                    status = self.controller.get_info('status/bootstrap-phase')
                    print(f"Tor bootstrap status: {status}")
                    
                    if 'PROGRESS=100' in status or 'TAG=done' in status:
                        print("Tor bootstrap completed successfully.")
                        return
                        
                    time.sleep(2)  # Check every 2 seconds
                    
                except Exception as e:
                    # Controller not ready yet
                    time.sleep(1)
                    continue
            
            # If we get here, bootstrap may have succeeded anyway
            try:
                if not hasattr(self, 'controller') or self.controller is None:
                    self.controller = Controller.from_port(port=9051)
                    self.controller.authenticate()
                print("Tor appears to be running (bootstrap status uncertain).")
            except Exception as e:
                print(f"Tor bootstrap failed: {e}")
                raise
                
        except Exception as e:
            print(f"Failed to start Tor: {e}")
            raise

    def new_identity(self):
        """
        Request a new Tor identity (new circuit).
        """
        try:
            self.controller.signal(Signal.NEWNYM)
            time.sleep(5)  # Wait for new circuit to establish
            print("New Tor identity requested.")
        except Exception as e:
            print(f"Failed to get new identity: {e}")
            raise

    def stop_tor(self):
        """
        Stop the Tor daemon.
        """
        if self.controller:
            try:
                self.controller.close()
            except:
                pass
        if self.process:
            self.process.terminate()
            self.process.wait()
            print("Tor stopped.")