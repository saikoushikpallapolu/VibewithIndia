import subprocess

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(f"CMD: {cmd}")
    print(f"STDOUT:\n{result.stdout}")
    if result.stderr:
        print(f"STDERR:\n{result.stderr}")

run_cmd("git status")
run_cmd("git add .")
run_cmd('git commit -m "Add initial repository structure"')
run_cmd("git push")
