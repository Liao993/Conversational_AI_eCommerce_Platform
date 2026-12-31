#!/usr/bin/env bash
# Runs the one Terraform version of this repo. It downloads it on first use and checks
# the checksum, so threads, CI, Cloud Shell and a Mac all run the same.
set -euo pipefail

VERSION=1.17.3
case "$(uname -s)_$(uname -m)" in
Linux_x86_64) platform=linux_amd64 sum=c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510 ;;
Darwin_arm64) platform=darwin_arm64 sum=1ec818694f4905a016f34daf131ea6e8a058d1c8fb031eca3b63a19d1f22d184 ;;
Darwin_x86_64) platform=darwin_amd64 sum=f5dc415ff9368b0856f3c97c90191bf4715f9f9cfcbd6e9c9926515cd1f9f2c4 ;;
*) echo "No Terraform for this system: $(uname -sm)" >&2 && exit 1 ;;
esac

root="$(cd "$(dirname "$0")/.." && pwd)"
bin="$root/.tools/terraform-$VERSION"
if [ ! -x "$bin/terraform" ]; then
  mkdir -p "$bin"
  zip="$bin/terraform.zip"
  curl -sSfL -o "$zip" "https://releases.hashicorp.com/terraform/$VERSION/terraform_${VERSION}_${platform}.zip"
  python3 -c 'import hashlib, sys; sys.exit(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != sys.argv[2])' "$zip" "$sum" || {
    echo "Wrong checksum for Terraform $VERSION." >&2
    rm "$zip"
    exit 1
  }
  python3 -m zipfile -e "$zip" "$bin"
  chmod +x "$bin/terraform"
  rm "$zip"
fi

CHECKPOINT_DISABLE=1 exec "$bin/terraform" "$@"
