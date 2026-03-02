# RPM Portability Guide: rpm2cpio and cpio

Complete reference guide for understanding RPM packages, extracting them with rpm2cpio and cpio, and making packages portable.

---

## Table of Contents
1. [RPM Packages Explained](#rpm-packages-explained)
2. [rpm2cpio Command](#rpm2cpio-command)
3. [cpio Command](#cpio-command)
4. [Using rpm2cpio and cpio Together](#using-rpm2cpio-and-cpio-together)
5. [Making Packages Portable](#making-packages-portable)
6. [Practical Examples](#practical-examples)
7. [Troubleshooting](#troubleshooting)

---

## RPM Packages Explained

### What is an RPM?
**RPM** (Red Hat Package Manager) is a package format for Linux distributions like:
- Fedora
- CentOS
- RHEL (Red Hat Enterprise Linux)
- OpenSUSE

### RPM File Structure
An RPM file is a binary container with multiple sections:

```
RPM File (example: nginx-1.20.0-1.el7.x86_64.rpm)
│
├── Lead Section
│   └── RPM signature information and basic metadata
│
├── Header Section (Metadata)
│   ├── Package name: "nginx"
│   ├── Version: "1.20.0"
│   ├── Release: "1.el7"
│   ├── Architecture: "x86_64"
│   ├── Dependencies (Requires)
│   ├── Conflicting packages (Conflicts)
│   ├── Post-install scripts (/usr/bin/systemctl restart nginx)
│   ├── Pre-install scripts
│   └── Other metadata
│
└── Payload Section (Compressed CPIO Archive)
    └── Actual file contents (compressed)
        ├── /usr/bin/nginx
        ├── /etc/nginx/nginx.conf
        ├── /usr/share/doc/nginx/
        └── ... (all other files)
```

### What Does `dnf install` Do?

When you run `dnf install nginx`:

1. **Dependency Resolution** - Checks what libraries are needed
2. **Download** - Fetches the RPM from repository
3. **Verification** - Checks signature and integrity
4. **Extract Payload** - Extracts files from RPM
5. **Run Pre-install Scripts** - Any setup scripts
6. **Copy Files** - Places files in correct system locations
7. **Run Post-install Scripts** - Registers services, creates users, etc.
8. **Database Update** - Records package in RPM database
9. **Cleanup** - Removes temporary files

**Example output:**
```
$ dnf install nginx
Dependencies resolved.
======================================================================
 Package         Arch      Version
======================================================================
Installing:
 nginx           x86_64    1.20.0-1.el7
 openssl         x86_64    1.0.2
 pcre            x86_64    8.32
======================================================================
[1/3] Installing openssl...
[2/3] Installing pcre...
[3/3] Installing nginx...
Complete!
```

---

## rpm2cpio Command

### What is rpm2cpio?

`rpm2cpio` converts an RPM package file into a **CPIO archive** format. It extracts the **payload section** (the actual files) from the RPM and outputs them as a CPIO stream.

### Syntax

```bash
rpm2cpio <rpm-file> [> output.cpio]
```

### What It Does

```
Input:  RPM file (with metadata and payload)
          ↓
    [rpm2cpio extracts payload]
          ↓
Output: CPIO archive (just the files, no metadata)
```

### Key Characteristics

| Feature | Details |
|---------|---------|
| **Privileges** | No root/sudo required |
| **System Impact** | None (read-only operation) |
| **Installation** | Not installed, just converts format |
| **Output** | Streams to STDOUT (use pipe or redirect) |
| **Post-install Scripts** | Ignored/not executed |
| **Dependencies** | Not handled |

### Basic Example

```bash
# Simple conversion
rpm2cpio nginx-1.20.0-1.el7.x86_64.rpm > nginx.cpio

# View what's in the CPIO
rpm2cpio nginx-1.20.0-1.el7.x86_64.rpm | cpio -t

# Output:
# -rw-r--r--   0 root     root         12345 ./usr/bin/nginx
# -rw-r--r--   0 root     root         56789 ./etc/nginx/nginx.conf
# ... (more files)
```

### Common Options

There are very few options for `rpm2cpio`:

```bash
# Check if rpm2cpio is available
which rpm2cpio

# Get help (rarely available)
rpm2cpio --help
```

### When to Use rpm2cpio

✅ **Good uses:**
- Examine RPM contents without installation
- Extract files for manual portability
- Inspect package structure
- Copy specific files from RPM
- Create portable application bundles

❌ **Not suitable for:**
- Installing packages (use `dnf install` instead)
- Running post-install scripts
- Handling dependencies automatically
- Creating system services

---

## cpio Command

### What is cpio?

`cpio` (Copy In and Copy Out) is a file archiver and extractor. It creates and extracts archives in CPIO format, similar to `tar`.

### CPIO Format

CPIO is one of the oldest archive formats in Unix:
- Preserves file structure
- Preserves permissions, timestamps, ownership
- Multiple format variants (old, newc, etc.)

### Basic Syntax

```bash
# Extract from archive
cpio -i [options] < input.cpio

# Create archive
cpio -o [options] < file_list > output.cpio

# List contents
cpio -t [options] < input.cpio
```

### Common Options

| Option | Full Name | Purpose |
|--------|-----------|---------|
| `-i` | --extract | Extract files from archive |
| `-o` | --create | Create archive from files |
| `-t` | --list | List archive contents |
| `-d` | --make-directories | Create directories as needed |
| `-m` | --preserve-modification-time | Keep original timestamps |
| `-v` | --verbose | Show each file being processed |
| `-u` | --unconditional | Overwrite existing files |
| `-R` | --owner | Restore original ownership |
| `-A` | --append | Append to existing archive |

### Extract Mode Examples

```bash
# Extract with directory creation and verbose output
cpio -idmv < archive.cpio

# Extract only specific files
cpio -idmv "*/nginx.conf" < archive.cpio

# Extract to a specific directory
cd /tmp && cpio -idmv < /path/to/archive.cpio

# Extract with original permissions
cpio -idmvR < archive.cpio
```

### List Mode Examples

```bash
# List all files in archive
cpio -t < archive.cpio

# Count total files
cpio -t < archive.cpio | wc -l

# Look for specific file
cpio -t < archive.cpio | grep nginx.conf
```

### Comparison with tar

| Feature | cpio | tar |
|---------|------|-----|
| Popularity | Old/less common | Very common |
| Compression | Limited | Excellent |
| Directory structure | Preserves | Preserves |
| Memory usage | Lower | Higher |
| Usage | System packages, archives | General purpose |

---

## Using rpm2cpio and cpio Together

### The Standard Pipeline

```bash
rpm2cpio <rpm-file> | cpio -idmv
```

### How It Works

```
Step 1: rpm2cpio extracts payload
RPM File → [rpm2cpio] → CPIO Stream
                          ↓
Step 2: cpio extracts files
CPIO Stream → [cpio -idmv] → Directory structure with files
                               ├── usr/
                               ├── etc/
                               └── var/
```

### Visual Flow

```
nginx-1.20.0.rpm
    ↓
rpm2cpio nginx-1.20.0.rpm
    ↓ (outputs CPIO binary data)
cpio -idmv
    ↓ (extracts files)
Current Directory /
├── usr/
│   ├── bin/
│   │   └── nginx
│   ├── sbin/
│   └── share/
├── etc/
│   └── nginx/
│       └── nginx.conf
└── var/
    ├── log/
    └── cache/
```

### Option Breakdown: `cpio -idmv`

| Option | What it does |
|--------|-------------|
| `-i` | **Extract** mode (not create) |
| `-d` | **Create directories** as needed |
| `-m` | **Maintain** original timestamps |
| `-v` | **Verbose** (show progress) |

### Complete Command Examples

```bash
# Extract with full output
rpm2cpio nginx-1.20.0.rpm | cpio -idmv

# Output example:
# 50 blocks
# ./usr/bin/nginx
# ./usr/sbin/nginx-debug
# ./etc/nginx/nginx.conf
# ./usr/share/doc/nginx/
# Complete!

# Extract silently
rpm2cpio nginx-1.20.0.rpm | cpio -idm

# Extract to temporary directory
mkdir /tmp/nginx-extract
cd /tmp/nginx-extract
rpm2cpio nginx-1.20.0.rpm | cpio -idmv
# Files now in /tmp/nginx-extract/
```

---

## Making Packages Portable

### What is Package Portability?

Portability means an application can run on **different systems** without:
- System installation (no root required)
- Package manager dependencies
- System library conflicts
- Fixed paths

### Approach 1: Extract and Repackage (rpm2cpio Method)

#### Steps

```bash
# 1. Create working directory
mkdir -p /tmp/build/myapp
cd /tmp/build/myapp

# 2. Extract RPM payload
rpm2cpio nginx-1.20.0.rpm | cpio -idmv

# 3. Check directory structure
ls -la
# usr/ etc/ var/

# 4. Create portable launcher script
cat > launcher.sh << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$SCRIPT_DIR/usr/bin:$SCRIPT_DIR/usr/sbin:$PATH"
export LD_LIBRARY_PATH="$SCRIPT_DIR/usr/lib:$SCRIPT_DIR/usr/lib64:$LD_LIBRARY_PATH"

# Run the application
exec "$SCRIPT_DIR/usr/bin/nginx" "$@"
EOF

chmod +x launcher.sh

# 5. Create tarball
cd /tmp/build
tar -czf nginx-portable.tar.gz myapp/

# 6. Test on another system
scp nginx-portable.tar.gz user@remote-system:/tmp/
# On remote system:
tar -xzf nginx-portable.tar.gz
./myapp/launcher.sh -v  # Should work!
```

### Approach 2: Container (Docker)

**Better for true portability:**

```dockerfile
# Dockerfile
FROM centos:7

RUN yum install -y nginx

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

```bash
# Build and run
docker build -t myapp-nginx .
docker run -p 8080:80 myapp-nginx

# Works on any system with Docker!
```

### Approach 3: AppImage

**Most portable (single file):**

```bash
# Create AppImage structure
mkdir AppDir
mkdir -p AppDir/usr/bin
mkdir -p AppDir/usr/lib

# Extract RPM into AppDir
rpm2cpio nginx.rpm | cpio -idmv --prefix AppDir

# Use appimagetool to convert
./appimagetool-x86_64.AppImage AppDir/ nginx.AppImage

# Result: Single executable file that works anywhere!
./nginx.AppImage
```

### What Makes a Package Portable?

| Factor | Solution |
|--------|----------|
| **Fixed paths** | Use relative paths or environment variables |
| **System dependencies** | Bundle them or use containers |
| **System libraries** | Set `LD_LIBRARY_PATH` |
| **System binaries** | Include needed binaries |
| **Configuration** | Use default or embedded configs |
| **User/permissions** | Adjust or skip permission requirements |

---

## Practical Examples

### Example 1: Extract and Run Simple Tool

```bash
# Goal: Get `curl` command without installing it

# 1. Download curl RPM (if you have it)
rpm2cpio curl-7.64.0.rpm | cpio -idmv

# 2. Check dependencies
ldd usr/bin/curl
#     linux-vdso.so.1
#     libcurl.so.4 => ./usr/lib64/libcurl.so.4
#     libc.so.6 => /lib64/libc.so.6

# 3. All dependencies are included! Run it:
export LD_LIBRARY_PATH=./usr/lib64:$LD_LIBRARY_PATH
./usr/bin/curl https://example.com

# ✅ Works!
```

### Example 2: Package Apache Web Server

```bash
# 1. Extract Apache
mkdir apache-portable
cd apache-portable
rpm2cpio httpd-2.4.6.rpm | cpio -idmv

# 2. Extract dependencies
rpm2cpio openssl.rpm | cpio -idmv
rpm2cpio apr.rpm | cpio -idmv
rpm2cpio apr-util.rpm | cpio -idmv

# 3. Create startup script
cat > start-apache.sh << 'EOF'
#!/bin/bash
APPDIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="$APPDIR/usr/bin:$APPDIR/usr/sbin:$PATH"
export LD_LIBRARY_PATH="$APPDIR/usr/lib:$APPDIR/usr/lib64:$LD_LIBRARY_PATH"

# Create required directories
mkdir -p "$APPDIR/var/log/httpd"
mkdir -p "$APPDIR/var/run/httpd"

# Run Apache
exec "$APPDIR/usr/sbin/httpd" -f "$APPDIR/etc/httpd/conf/httpd.conf" "$@"
EOF

chmod +x start-apache.sh

# 4. Package for distribution
cd ..
tar -czf apache-portable.tar.gz apache-portable/

# 5. User can extract and run anywhere:
tar -xzf apache-portable.tar.gz
cd apache-portable
./start-apache.sh
```

### Example 3: Extract Specific Files

```bash
# Extract only configuration files
rpm2cpio nginx.rpm | cpio -idmv "*/nginx.conf"

# Extract only binaries
rpm2cpio nginx.rpm | cpio -idmv "*/usr/bin/*"

# Extract excluding documentation
rpm2cpio nginx.rpm | cpio -idmv --exclude="*/usr/share/doc/*"
```

### Example 4: Check RPM Contents Before Extraction

```bash
# See what's in the RPM
rpm2cpio nginx.rpm | cpio -tv

# Count files
rpm2cpio nginx.rpm | cpio -t | wc -l

# Find specific files
rpm2cpio nginx.rpm | cpio -t | grep "\.conf$"

# Show sizes
rpm2cpio nginx.rpm | cpio -tv | awk '{print $6, $NF}'
```

---

## Troubleshooting

### Issue: "rpm2cpio: command not found"

**Solution:** Install rpm tools

```bash
# On Fedora/CentOS
dnf install rpm

# On Ubuntu/Debian (if needed)
apt-get install rpm2cpio
```

### Issue: "cpio: command not found"

**Solution:** Install cpio

```bash
# On any Linux
dnf install cpio          # Fedora/CentOS
apt-get install cpio      # Ubuntu/Debian
```

### Issue: Extracted Files Don't Run (Missing Dependencies)

**Problem:**
```bash
./usr/bin/myapp
./usr/bin/myapp: error while loading shared libraries: libfoo.so.1:
cannot open shared object file: No such file or directory
```

**Solution:**
```bash
# 1. Find missing library in another RPM
rpm2cpio libfoo.rpm | cpio -idmv

# 2. Set library path
export LD_LIBRARY_PATH=./usr/lib64:$LD_LIBRARY_PATH

# 3. Try again
./usr/bin/myapp
```

### Issue: "Permission Denied" After Extraction

**Problem:**
```bash
./usr/bin/nginx
bash: ./usr/bin/nginx: Permission denied
```

**Solution:**
```bash
# Files lost execute permission during extraction
chmod +x usr/bin/nginx
chmod +x usr/sbin/*

# Make it portable and executable
chmod -R +x usr/bin/ usr/sbin/

# Try again
./usr/bin/nginx
```

### Issue: Post-install Scripts Not Running

**Problem:** Scripts that setup configuration or services don't run

**Solution:** Run them manually

```bash
# Check if RPM contains scripts
rpm -qp --scripts myapp.rpm

# View the scripts
rpm -qp --scripts myapp.rpm | head -50

# Run manually (if safe)
bash /path/to/script.sh
```

### Issue: Relative vs Absolute Paths

**Problem:**
```bash
./usr/bin/myapp
# App looks for /etc/myapp/config.conf (absolute path)
# Fails because it's actually at ./etc/myapp/config.conf
```

**Solution:** Use wrapper script

```bash
#!/bin/bash
APPDIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="$APPDIR/usr/bin:$PATH"
export LD_LIBRARY_PATH="$APPDIR/usr/lib64:$LD_LIBRARY_PATH"

# Redirect config path
export MYAPP_CONFIG="$APPDIR/etc/myapp/config.conf"

exec "$APPDIR/usr/bin/myapp" "$@"
```

### Issue: System Services Don't Start

**Problem:**
```bash
./usr/bin/mysqld
# Expected datbase user doesn't exist
# Can't create /var/lib/mysql (needs root)
```

**Solution:**
- Use containers (Docker) instead
- Create portable version without system services
- Use local directories instead of `/var/lib/`

```bash
mkdir -p ./data
./usr/bin/mysqld --datadir=./data
```

---

## Quick Reference

### One-Liner Commands

```bash
# Extract entire RPM
rpm2cpio package.rpm | cpio -idmv

# See RPM contents without extracting
rpm2cpio package.rpm | cpio -tv

# Extract to specific directory
rpm2cpio package.rpm | cpio -idmv -C 512

# Count files in RPM
rpm2cpio package.rpm | cpio -t | wc -l

# Find file in RPM
rpm2cpio package.rpm | cpio -t | grep "filename"

# Extract only certain files
rpm2cpio package.rpm | cpio -idmv "*/bin/*"
```

### Directory Structure After Extraction

Typical layout:

```
current-directory/
├── usr/
│   ├── bin/          (executables)
│   ├── sbin/         (system binaries)
│   ├── lib/          (32-bit libraries)
│   ├── lib64/        (64-bit libraries)
│   └── share/        (documentation, data)
├── etc/              (configuration files)
├── var/              (variable data, logs)
└── opt/              (optional packages)
```

### Launcher Script Template

```bash
#!/bin/bash
# Universal launcher for portable applications

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Add to PATH
export PATH="$SCRIPT_DIR/usr/bin:$SCRIPT_DIR/usr/sbin:$PATH"

# Add to library path
export LD_LIBRARY_PATH="$SCRIPT_DIR/usr/lib:$SCRIPT_DIR/usr/lib64:$LD_LIBRARY_PATH"

# Optional: Set application-specific variables
export APP_HOME="$SCRIPT_DIR"
export APP_CONFIG="$SCRIPT_DIR/etc/myapp/config.conf"

# Run the application
APP_BIN="$SCRIPT_DIR/usr/bin/myapp"

if [ ! -x "$APP_BIN" ]; then
    echo "Error: $APP_BIN not found or not executable"
    exit 1
fi

exec "$APP_BIN" "$@"
```

---

## Summary

| Topic | Key Point |
|-------|-----------|
| **RPM** | Binary package format with metadata and files |
| **rpm2cpio** | Converts RPM to CPIO archive (extract payload) |
| **cpio** | Archive tool to extract/create CPIO files |
| **Together** | `rpm2cpio pkg.rpm \| cpio -idmv` extracts files |
| **Portable** | Use launcher scripts, bundle dependencies, or use containers |
| **Limitations** | Post-install scripts, dependencies, permission issues |
| **Better alternatives** | Docker for production, AppImage for single file |

---

**Last Updated:** February 2026
**For Questions:** Refer to specific section above
