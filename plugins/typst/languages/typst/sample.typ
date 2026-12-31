= Results
#import "@preview/cetz:0.3.1": canvas
// a remark
#let greet(name) = {
  if name == none { return [nobody] }
  "Hello " + name
}
#set text(size: 11pt)

See #link("https://typst.app") and *bold* text: $x^2 + 1$.

```rust
fn main() {}
```
