(ns shop.cart
  (:require [clojure.string :as str]))

;; Prices are in cents.
(def tax-rate 0.08)

(defrecord Item [name price qty])

(defprotocol Printable
  (render [this]))

(defn subtotal
  "Sums price by quantity."
  [items]
  (reduce + 0 (map (fn [{:keys [price qty]}] (* price qty)) items)))

(defn total [items]
  (let [base (subtotal items)]
    (long (+ base (* base tax-rate)))))

(defmacro unless [test & body]
  `(if ~test nil (do ~@body)))

(defmulti label :kind)

(defn -main [& _args]
  (let [cart [(->Item "tea" 450 2)]]
    (when (pos? (total cart))
      (println (str/upper-case "total") (total cart) true nil))))
