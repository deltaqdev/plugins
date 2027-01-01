import gleam/io
import gleam/list

/// A thing to buy.
pub type Item {
  Item(name: String, cents: Int)
}

pub const limit = 100

pub fn total(items: List(Item)) -> Int {
  list.fold(items, 0, fn(sum, item) { sum + item.cents })
}

fn describe(amount: Int) -> String {
  case amount > limit {
    True -> "large"
    False -> "small"
  }
}

pub fn main() {
  let items = [Item("tea", 450), Item(name: "cup", cents: 90)]
  items
  |> total
  |> describe
  |> io.println
}
