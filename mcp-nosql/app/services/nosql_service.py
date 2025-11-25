"""Simple NoSQL service for fury CLI commands."""

import asyncio
import json
import subprocess
import aiofiles
import os


class NoSQLService:
    """Simple service to execute NoSQL queries using fury CLI."""

    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _get_app_name(self, environment: str) -> str:
        env_map = {
            "TEST": "3PL-INTEGRATOR-TEST",
            "STAGE": "3plintegratorstage",
            "PROD": "3PL-INTEGRATOR-PROD"
        }
        return env_map.get(environment.upper(), "3PL-INTEGRATOR-TEST")

    def _get_collection_name(self, environment: str, collection: str) -> str:
        """Map collection names - SPR maps to SALE-PROCESS-RECORD in all environments."""
        return {
            "PROCESS": "process",
            "SPR": "SALE-PROCESS-RECORD",
            "EVENT": "event"
        }.get(collection.upper(), "process")

    def _get_fury_path(self) -> str:
        """Get the full path to the fury command."""
        import shutil

        # First, try to find fury in the system PATH
        fury_path = shutil.which("fury")
        if fury_path:
            return fury_path

        # If not in PATH, try common installation locations
        home = os.path.expanduser("~")
        common_paths = [
            # User-specific installations
            f"{home}/.fury/bin/fury",
            f"{home}/.fury/fury_venv/bin/fury",
            f"{home}/.local/bin/fury",
            # System-wide installations
            "/opt/homebrew/bin/fury",  # macOS Homebrew
            "/usr/local/bin/fury",     # macOS / Linux
            "/usr/bin/fury",           # Linux
            "/snap/bin/fury",          # Snap packages
        ]

        for path in common_paths:
            if os.path.exists(path) and os.access(path, os.X_OK):
                return path

        # If still not found, try to source from common shell profiles
        # This helps when fury is installed via package managers that modify shell profiles
        shell_paths = []
        for profile in [".bashrc", ".zshrc", ".profile"]:
            profile_path = os.path.join(home, profile)
            if os.path.exists(profile_path):
                try:
                    with open(profile_path, 'r') as f:
                        for line in f:
                            if 'PATH=' in line and 'fury' in line:
                                # Extract path from PATH export
                                import re
                                path_match = re.search(r'PATH=([^:]+)', line)
                                if path_match:
                                    potential_path = os.path.join(path_match.group(1), 'fury')
                                    if os.path.exists(potential_path):
                                        shell_paths.append(potential_path)
                except:
                    pass

        for path in shell_paths:
            if os.path.exists(path) and os.access(path, os.X_OK):
                return path

        # As last resort, return just "fury" and let the error be handled by the caller
        return "fury"

    async def execute_query(self, environment: str, collection: str, payload: dict) -> dict:
        """Execute NoSQL query or count using fury CLI."""
        app_name = self._get_app_name(environment)
        collection_name = self._get_collection_name(environment, collection)

        # Write payload
        async with aiofiles.open("payload.json", 'w') as f:
            await f.write(json.dumps(payload))

        # Get full path to fury command
        fury_path = self._get_fury_path()

        # Determine command based on payload type
        if "count" in payload:
            cmd = f"{fury_path} services nosql count {app_name} {collection_name} payload.json"
        else:
            cmd = f"{fury_path} services nosql find {app_name} {collection_name} payload.json out.json"

        try:
            process = await asyncio.create_subprocess_shell(
                f'echo "y" | {cmd}',
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=30
            )

            if process.returncode == 0:
                if "count" in payload:
                    # For count operations, result comes from stdout
                    stdout_str = stdout.decode().strip()
                    try:
                        # Try to parse as JSON first
                        count_result = json.loads(stdout_str)
                        return {"success": True, "count": count_result}
                    except json.JSONDecodeError:
                        # If not JSON, try to extract number directly
                        try:
                            count_value = int(stdout_str)
                            return {"success": True, "count": count_value}
                        except ValueError:
                            return {"success": True, "count": stdout_str}
                else:
                    # For find operations, result comes from out.json file
                    try:
                        async with aiofiles.open("out.json", 'r') as f:
                            content = await f.read()
                        data = json.loads(content)
                        return {"success": True, "data": data}
                    except Exception as e:
                        return {"success": False, "error": f"Failed to read output: {e}"}
            else:
                error_msg = stderr.decode().strip() if stderr else "Unknown error"
                return {"success": False, "error": error_msg}

        except asyncio.TimeoutError:
            return {"success": False, "error": "Command timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
