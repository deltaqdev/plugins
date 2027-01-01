package inventory

import "core:fmt"

// The most items one shelf holds.
CAPACITY :: 16

Kind :: enum {
	Tool,
	Part,
}

Item :: struct {
	name:  string,
	count: int,
	kind:  Kind,
}

total :: proc(items: []Item) -> (sum: int) {
	for item in items {
		sum += item.count
	}
	return
}

main :: proc() {
	items := []Item{{"saw", 2, .Tool}, {"bolt", 40, .Part}}
	if total(items) > CAPACITY {
		fmt.println("too full", total(items))
	}
}
