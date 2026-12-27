-- Placeholder town square layout (studs, ground at y = 0). A TownSquare model with a
-- "Markers" folder (Moment_<Name>, UploadSpot, PlayerSpawn) overrides these positions.
return {
	Size = 180,
	PlayerSpawn = { x = 0, z = 55 },
	UploadSpot = { x = -52, z = 42 },
	Markers = {
		SeagullSandwich = { x = 38, z = 28, yaw = 0 },
		StreetProposal = { x = 0, z = -22, yaw = 180 },
		HeroRevolvingDoor = { x = 55, z = -40, yaw = 135 },
		RaccoonCake = { x = -45, z = -28, yaw = -135 },
		RobotPortal = { x = -8, z = -60, yaw = 180 },
	},
}
