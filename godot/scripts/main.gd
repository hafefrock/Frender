extends Node3D

const DURATION := 15.0
const YELLOW := Color(1.0, 0.76, 0.10)
const YELLOW_LIGHT := Color(1.0, 0.84, 0.28)
const BLACK := Color(0.012, 0.015, 0.022)
const BLACK_FABRIC := Color(0.028, 0.033, 0.045)
const WHITE := Color(0.97, 0.97, 0.91)
const HAIR := Color(0.012, 0.014, 0.018)

var character: Node3D
var head_pivot: Node3D
var camera: Camera3D
var arms: Array[Node3D] = []
var legs: Array[Node3D] = []
var elapsed := 0.0
var camera_home := Vector3(0.0, 1.72, 7.7)

func _ready() -> void:
	_setup_world()
	_build_character()

func _setup_world() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.018, 0.028, 0.052)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.56, 0.64, 0.82)
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 1.1
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.28
	world.environment = env
	add_child(world)

	var key := DirectionalLight3D.new()
	key.name = "WarmKeyLight"
	key.rotation_degrees = Vector3(-34.0, -28.0, 0.0)
	key.light_color = Color(1.0, 0.83, 0.62)
	key.light_energy = 2.1
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 18.0
	add_child(key)

	var fill := OmniLight3D.new()
	fill.name = "CoolFillLight"
	fill.position = Vector3(-3.2, 2.8, 2.8)
	fill.light_color = Color(0.28, 0.55, 1.0)
	fill.light_energy = 1.7
	fill.omni_range = 9.0
	add_child(fill)

	var rim := OmniLight3D.new()
	rim.name = "HairRimLight"
	rim.position = Vector3(2.8, 3.4, -1.8)
	rim.light_color = Color(0.34, 0.72, 1.0)
	rim.light_energy = 2.6
	rim.omni_range = 7.0
	add_child(rim)

	camera = Camera3D.new()
	camera.name = "CinematicCamera"
	camera.position = camera_home
	camera.fov = 32.0
	camera.near = 0.05
	camera.far = 80.0
	add_child(camera)
	camera.current = true
	camera.look_at(Vector3(0.0, 1.62, 0.0), Vector3.UP)

	var floor := MeshInstance3D.new()
	floor.name = "StudioFloor"
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(30.0, 30.0)
	floor.mesh = floor_mesh
	floor.position.y = -0.17
	floor.material_override = _mat(Color(0.035, 0.047, 0.072), 0.88)
	add_child(floor)

	var backdrop := MeshInstance3D.new()
	backdrop.name = "StudioBackdrop"
	var wall_mesh := PlaneMesh.new()
	wall_mesh.size = Vector2(16.0, 10.0)
	backdrop.mesh = wall_mesh
	backdrop.position = Vector3(0.0, 3.4, -2.8)
	backdrop.rotation_degrees.x = 90.0
	backdrop.material_override = _mat(Color(0.022, 0.034, 0.062), 0.94)
	add_child(backdrop)

	_cylinder(self, "DisplayPlinth", Vector3(0.0, -0.085, 0.0), 0.92, 0.17, Color(0.055, 0.075, 0.11), 64)

func _mat(color: Color, roughness := 0.62, metallic := 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	material.metallic = metallic
	material.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	return material

func _sphere(parent: Node3D, name: String, pos: Vector3, scale: Vector3, color: Color, roughness := 0.58) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	mesh.radial_segments = 48
	mesh.rings = 24
	node.mesh = mesh
	node.position = pos
	node.scale = scale
	node.material_override = _mat(color, roughness)
	parent.add_child(node)
	return node

func _box(parent: Node3D, name: String, pos: Vector3, size: Vector3, color: Color, roughness := 0.65) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = pos
	node.material_override = _mat(color, roughness)
	parent.add_child(node)
	return node

func _capsule(parent: Node3D, name: String, pos: Vector3, radius: float, height: float, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = height
	mesh.radial_segments = 32
	mesh.rings = 12
	node.mesh = mesh
	node.position = pos
	node.material_override = _mat(color, 0.72)
	parent.add_child(node)
	return node

func _cylinder(parent: Node3D, name: String, pos: Vector3, radius: float, height: float, color: Color, segments := 48) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = segments
	node.mesh = mesh
	node.position = pos
	node.material_override = _mat(color, 0.42, 0.18)
	parent.add_child(node)
	return node

func _build_character() -> void:
	character = Node3D.new()
	character.name = "Frocks"
	add_child(character)

	# Compact torso silhouette and layered black T-shirt.
	_sphere(character, "ShirtTorso", Vector3(0.0, 1.47, 0.0), Vector3(0.92, 1.05, 0.48), BLACK_FABRIC, 0.82)
	_sphere(character, "ChestShape", Vector3(0.0, 1.78, 0.015), Vector3(0.94, 0.46, 0.47), BLACK, 0.76)
	_sphere(character, "ShirtHem", Vector3(0.0, 0.99, 0.0), Vector3(0.78, 0.12, 0.43), BLACK, 0.88)
	_sphere(character, "Neck", Vector3(0.0, 2.06, 0.0), Vector3(0.29, 0.34, 0.29), YELLOW)
	_sphere(character, "CollarShadow", Vector3(0.0, 1.99, 0.035), Vector3(0.34, 0.12, 0.31), BLACK)

	# Head pivot allows subtle independent head motion.
	head_pivot = Node3D.new()
	head_pivot.name = "HeadPivot"
	head_pivot.position = Vector3(0.0, 2.12, 0.0)
	character.add_child(head_pivot)
	_sphere(head_pivot, "Head", Vector3(0.0, 0.34, 0.0), Vector3(0.76, 0.82, 0.69), YELLOW, 0.48)
	_sphere(head_pivot, "Jaw", Vector3(0.0, 0.12, 0.13), Vector3(0.58, 0.42, 0.52), YELLOW, 0.52)
	_sphere(head_pivot, "LeftEar", Vector3(-0.39, 0.30, 0.0), Vector3(0.16, 0.23, 0.17), YELLOW)
	_sphere(head_pivot, "RightEar", Vector3(0.39, 0.30, 0.0), Vector3(0.16, 0.23, 0.17), YELLOW)

	# Short black hair with separate swept fringe locks.
	_sphere(head_pivot, "HairCap", Vector3(0.0, 0.69, -0.025), Vector3(0.79, 0.35, 0.72), HAIR, 0.34)
	_sphere(head_pivot, "HairBack", Vector3(0.0, 0.43, -0.30), Vector3(0.72, 0.42, 0.43), HAIR, 0.4)
	_sphere(head_pivot, "FringeCenter", Vector3(0.0, 0.57, 0.43), Vector3(0.36, 0.19, 0.20), HAIR, 0.34)
	_sphere(head_pivot, "FringeLeft", Vector3(-0.29, 0.53, 0.39), Vector3(0.29, 0.17, 0.19), HAIR, 0.34)
	_sphere(head_pivot, "FringeRight", Vector3(0.29, 0.54, 0.39), Vector3(0.29, 0.17, 0.19), HAIR, 0.34)
	_sphere(head_pivot, "SideburnLeft", Vector3(-0.34, 0.25, 0.18), Vector3(0.13, 0.28, 0.18), HAIR, 0.4)
	_sphere(head_pivot, "SideburnRight", Vector3(0.34, 0.25, 0.18), Vector3(0.13, 0.28, 0.18), HAIR, 0.4)

	# Narrow eyes and strong brows keep Frocks' recognizable expression.
	for side in [-1.0, 1.0]:
		_sphere(head_pivot, "EyeWhite", Vector3(side * 0.205, 0.37, 0.565), Vector3(0.18, 0.095, 0.065), WHITE, 0.28)
		_sphere(head_pivot, "Iris", Vector3(side * 0.205, 0.365, 0.62), Vector3(0.073, 0.078, 0.032), Color(0.055, 0.085, 0.12), 0.24)
		_sphere(head_pivot, "Pupil", Vector3(side * 0.205, 0.365, 0.646), Vector3(0.032, 0.052, 0.018), BLACK, 0.18)
		var brow := _box(head_pivot, "StrongEyebrow", Vector3(side * 0.205, 0.515, 0.58), Vector3(0.29, 0.075, 0.075), HAIR, 0.42)
		brow.rotation.z = side * -0.14
	_sphere(head_pivot, "Nose", Vector3(0.0, 0.235, 0.64), Vector3(0.105, 0.12, 0.095), YELLOW_LIGHT)
	_box(head_pivot, "Mouth", Vector3(0.0, 0.075, 0.625), Vector3(0.19, 0.026, 0.025), Color(0.19, 0.045, 0.025), 0.7)

	# Sleeves, forearms and clenched hands are separate pivoted pieces.
	for side in [-1.0, 1.0]:
		var arm_pivot := Node3D.new()
		arm_pivot.name = "ArmPivot"
		arm_pivot.position = Vector3(side * 0.53, 1.83, 0.0)
		character.add_child(arm_pivot)
		var upper := _capsule(arm_pivot, "UpperArm", Vector3(0.0, -0.28, 0.0), 0.17, 0.58, BLACK_FABRIC)
		upper.rotation.z = side * -0.08
		_sphere(arm_pivot, "SleeveCap", Vector3(0.0, -0.09, 0.0), Vector3(0.38, 0.29, 0.37), BLACK)
		_sphere(arm_pivot, "Elbow", Vector3(0.0, -0.55, 0.0), Vector3(0.19, 0.19, 0.19), BLACK_FABRIC)
		_capsule(arm_pivot, "Forearm", Vector3(0.0, -0.77, 0.015), 0.125, 0.48, BLACK_FABRIC)
		_sphere(arm_pivot, "Fist", Vector3(0.0, -1.02, 0.055), Vector3(0.23, 0.22, 0.22), YELLOW)
		arms.append(arm_pivot)

	# Straight black trousers with shaped knees and clean sneakers.
	for side in [-1.0, 1.0]:
		var leg_pivot := Node3D.new()
		leg_pivot.name = "LegPivot"
		leg_pivot.position = Vector3(side * 0.245, 0.94, 0.0)
		character.add_child(leg_pivot)
		_capsule(leg_pivot, "TrouserLeg", Vector3(0.0, -0.36, 0.0), 0.155, 0.82, BLACK_FABRIC)
		_sphere(leg_pivot, "KneeShape", Vector3(0.0, -0.43, 0.04), Vector3(0.29, 0.27, 0.31), BLACK_FABRIC)
		_sphere(leg_pivot, "Ankle", Vector3(0.0, -0.73, 0.0), Vector3(0.24, 0.20, 0.26), BLACK)
		_sphere(leg_pivot, "ShoeSole", Vector3(0.0, -0.875, 0.025), Vector3(0.39, 0.105, 0.53), Color(0.07, 0.075, 0.085), 0.48)
		_sphere(leg_pivot, "Sneaker", Vector3(0.0, -0.82, 0.07), Vector3(0.35, 0.19, 0.48), BLACK, 0.38)
		legs.append(leg_pivot)

func _process(delta: float) -> void:
	# Accumulated fixed-step time keeps Movie Maker renders repeatable.
	elapsed = fmod(elapsed + delta, DURATION)
	if character == null:
		return
	var t := elapsed
	character.position.y = 0.018 * sin(t * TAU / 3.2)
	character.rotation.y = 0.075 * sin(t * TAU / 8.0)
	character.scale = Vector3.ONE * (1.0 + 0.004 * sin(t * TAU / 3.2))
	head_pivot.rotation.y = 0.045 * sin(t * TAU / 5.5)
	head_pivot.rotation.x = 0.018 * sin(t * TAU / 4.0)
	for i in range(arms.size()):
		var direction := -1.0 if i == 0 else 1.0
		arms[i].rotation.z = direction * (0.045 + 0.055 * sin(t * 1.7 + float(i) * 0.8))
		arms[i].rotation.x = 0.025 * sin(t * 1.3 + float(i))
	for i in range(legs.size()):
		legs[i].rotation.x = 0.012 * sin(t * 1.5 + float(i) * PI)
	camera.position = camera_home + Vector3(0.10 * sin(t * TAU / 10.0), 0.025 * sin(t * TAU / 7.0), -0.12 * sin(t * TAU / 15.0))
	camera.look_at(Vector3(0.0, 1.62, 0.0), Vector3.UP)
