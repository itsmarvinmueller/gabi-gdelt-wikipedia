import os
import urllib.request
import sys

INPUT_FILE = "/tmp/packages.txt"
OUTPUT_DIR = "/opt/spark/jars"
MAVEN_BASE = "https://repo1.maven.org/maven2"

print(f"Starting JAR download to {OUTPUT_DIR}...")

if not os.path.exists(INPUT_FILE):
    print("No packages.txt found!")
    sys.exit(1)

with open(INPUT_FILE, "r") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
            
        try:
            group, artifact, version = line.split(":")
            group_path = group.replace(".", "/")
            file_name = f"{artifact}-{version}.jar"
            url = f"{MAVEN_BASE}/{group_path}/{artifact}/{version}/{file_name}"
            dest_path = os.path.join(OUTPUT_DIR, file_name)
            print(f"⬇Downloading {line}...")

            urllib.request.urlretrieve(url, dest_path)
            print(f"Saved to {dest_path}")
            
        except Exception as e:
            print(f"Error downloading {line}: {e}")
            sys.exit(1)

print("All JARs downloaded successfully.")