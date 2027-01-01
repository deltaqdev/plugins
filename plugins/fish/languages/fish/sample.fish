#!/usr/bin/env fish

# Activate the nearest virtual environment.
set -g venv_name .venv

function find_venv --description "Walk up to a venv"
    set -l dir $PWD
    while test "$dir" != /
        if test -d "$dir/$venv_name"
            echo "$dir/$venv_name"
            return 0
        end
        set dir (path dirname $dir)
    end
    return 1
end

function activate
    set -l found (find_venv)
    or begin
        echo "no environment found" >&2
        return 1
    end
    source $found/bin/activate.fish
end

for tool in git rg fd
    command -q $tool; or echo missing $tool
end
