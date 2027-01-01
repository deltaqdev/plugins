class_name Player
extends CharacterBody2D

# Emitted when health runs out.
signal died(name)

const SPEED := 200.0
@export var health: int = 3

enum State { IDLE, RUNNING }

var state = State.IDLE

func _physics_process(delta: float) -> void:
	var direction := Input.get_vector("left", "right", "up", "down")
	velocity = direction * SPEED
	if velocity.length() > 0:
		state = State.RUNNING
	else:
		state = State.IDLE
	move_and_slide()

func hurt(amount: int = 1) -> void:
	health -= amount
	if health <= 0:
		died.emit("player")
		queue_free()

class Bag:
	var items := []
