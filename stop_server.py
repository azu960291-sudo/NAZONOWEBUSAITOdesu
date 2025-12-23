import psutil
import os
import sys

def stop_server():
    """
    Finds and terminates the Python process running the 'app.py' script.
    """
    server_script_name = "app.py"
    process_found = False
    
    # Iterate over all running processes
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            # Check if the process is a python process and is running our app.py
            cmdline = proc.info.get('cmdline')
            if cmdline and 'python' in proc.name().lower() and any(server_script_name in arg for arg in cmdline):
                
                # Avoid killing the stop_server.py script itself
                if sys.argv[0] in cmdline:
                    continue

                print(f"サーバープロセスが見つかりました。PID: {proc.pid}, コマンド: {' '.join(cmdline)}")
                print(f"プロセス {proc.pid} を終了します...")
                
                proc.terminate() # Send a graceful termination signal
                try:
                    proc.wait(timeout=5) # Wait for the process to terminate
                    print(f"プロセス {proc.pid} は正常に終了しました。")
                except psutil.TimeoutExpired:
                    print(f"プロセス {proc.pid} はタイムアウトしました。強制終了します...")
                    proc.kill() # Force kill if it doesn't terminate gracefully
                    print(f"プロセス {proc.pid} は強制終了されました。")
                
                process_found = True
                # break # Uncomment if you only expect one server instance

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            # Process might have been terminated already or we don't have permissions
            pass

    if not process_found:
        print("実行中のサーバープロセスは見つかりませんでした。")

if __name__ == "__main__":
    stop_server()
