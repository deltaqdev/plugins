#!/usr/bin/env nu

# Summarize the largest files under a folder.
const LIMIT = 10

def largest [root: path, --count: int = 10] {
    ls --all $root
    | where type == file
    | sort-by size --reverse
    | first $count
}

module report {
    export def title [name: string] {
        $"== ($name) =="
    }
}

def main [folder: path = "."] {
    let rows = (largest $folder --count $LIMIT)
    if ($rows | is-empty) {
        print "nothing here"
    } else {
        for row in $rows { print $row.name }
    }
}
