import pandas as pd
import random

info_logs = [
    "System boot completed successfully",
    "User login successful",
    "Service started normally",
    "Backup completed successfully",
    "Network interface initialized",
    "Disk mounted successfully",
]

warning_logs = [
    "CPU usage exceeded threshold",
    "Memory usage reached 80 percent",
    "Disk space running low",
    "High network latency detected",
    "Application response time increased",
    "Frequent reconnect attempts observed",
]

error_logs = [
    "Authentication failed for root user",
    "Database connection failed",
    "File not found exception",
    "Permission denied while accessing file",
    "Service crashed unexpectedly",
    "Unable to connect to remote server",
]

critical_logs = [
    "Kernel panic detected",
    "System overheating detected",
    "Disk failure imminent",
    "Multiple failed login attempts detected",
    "Critical filesystem corruption detected",
    "Memory allocation failure detected",
]

data = []

for _ in range(25):
    data.append([random.choice(info_logs), "INFO"])
    data.append([random.choice(warning_logs), "WARNING"])
    data.append([random.choice(error_logs), "ERROR"])
    data.append([random.choice(critical_logs), "CRITICAL"])

df = pd.DataFrame(data, columns=["message", "severity"])

df = df.sample(frac=1).reset_index(drop=True)

df.to_csv("data/logs.csv", index=False)

print("Dataset created:", len(df))