#!/bin/bash
# Copies the shop into the empty workspace and makes the first commit.
set -eu
cp -R "$(dirname "$0")/../../shop/." .
git init -q .
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm start
