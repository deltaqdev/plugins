#!/usr/bin/env perl
use strict;
use warnings;

# Count words in the files named on the command line.
package Counter;

my %seen;
our $LIMIT = 10;

sub add_line {
    my ($line) = @_;
    for my $word (split /\s+/, lc $line) {
        next unless length $word;
        $seen{$word}++;
    }
}

sub report {
    my @top = sort { $seen{$b} <=> $seen{$a} } keys %seen;
    splice @top, $LIMIT if @top > $LIMIT;
    printf "%-10s %d\n", $_, $seen{$_} for @top;
    return scalar @top;
}

package main;

while (my $line = <>) {
    chomp $line;
    Counter::add_line($line);
}
Counter::report() or die "nothing to count\n";
