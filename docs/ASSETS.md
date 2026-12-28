# Asset contract (stage 1)

The code thread owns everything outside `assets/`. The asset thread owns `assets/`.
The game runs without any asset (coloured placeholder blocks are used), so files can arrive one by one.

## Where files go
| Folder | In game | Format |
|---|---|---|
| `assets/models/<Name>` | `ReplicatedStorage.Assets.Models.<Name>` | `.rbxm`, `.rbxmx`, or `<Name>.luau` returning `function(): Model` |
| `assets/vfx/<Name>` | `ReplicatedStorage.Assets.VFX.<Name>` | `.rbxm`/`.rbxmx`: a BasePart or Attachment holding ParticleEmitters |
| `assets/source/` | not synced | `.blend`, `.fbx`, textures, concept art |
| `assets/AssetIds.luau` | `ReplicatedStorage.Assets.AssetIds` | uploaded sound ids |

A MeshPart only works after its mesh is uploaded to Roblox. Part-built voxel models (or Luau builders) need no upload.

## Model rules
- `Model` with a `PrimaryPart`. The model pivot is at the **bottom centre** (feet), front faces **-Z**.
- All parts anchored, `CanCollide = false`, `CanQuery = false`. Keep each actor under about 60 parts (phones).
- The game moves the whole model with `PivotTo`. No rigs or animations needed in stage 1.
- Scale: a player is about 5 studs tall.

## Model names and rough size (studs, W x H x D)
| Name | Size | Used in moment |
|---|---|---|
| `Seagull` | 2.5 x 2 x 3 | Sandwich Heist |
| `SandwichGuy` | 2 x 5 x 1.5 | Sandwich Heist |
| `Sandwich` | 1 x 0.6 x 1 | Sandwich Heist |
| `Proposer` | 2 x 5 x 1.5 | Street Proposal |
| `Partner` | 2 x 5 x 1.5 | Street Proposal |
| `Cat` | 1.2 x 1.5 x 2 | Ledge Cat |
| `DriverRed` | 2 x 5 x 1.5 | Parking Fight |
| `DriverBlue` | 2 x 5 x 1.5 | Parking Fight |
| `CarRed` | 6 x 5 x 11 | Parking Fight |
| `CarBlue` | 6 x 5 x 11 | Parking Fight |
| `Performer` | 2 x 5 x 1.5 | Hat Thief |
| `Hat` | 1.5 x 1 x 1.5 | Hat Thief |
| `Dog` | 1.5 x 2.5 x 3.5 | Hat Thief |

World props (optional, replace the placeholder square; positions come from `src/shared/Config/World.luau`):
`Building` (scaled per lot), `Fountain` 12 x 6 x 12, `Bench` 6 x 3 x 2, `WifiSpot` 6 x 10 x 6, `FoodCart` 6 x 7 x 4, `Tree` 6 x 12 x 6.

## VFX names
`VFX_MomentAlert` (warning sign), `VFX_Payoff` (the big beat), `VFX_CameraFlash` (record start), `VFX_UploadSuccess` (at the Wi-Fi spot).
The code calls `ParticleEmitter:Emit(n)` on each emitter, reading `n` from the attribute `EmitCount` (default 15).

## UI
UI is code-only in stud style (`src/client/UI`). The asset thread does not need to deliver UI art.

## Player houses
Models `House_Room`, `House_Apartment`, `House_Loft`, `House_Mansion`, `House_SkyMansion` and `HouseForSale`, each with a PrimaryPart pivot at bottom centre and the front towards -Z. Invisible parts inside each house: `Floor` (usable room = Size.X by Size.Z, sizes as in `Config/Homes`), `HomeDoor`, `HomeSpawn`, `HomeScreen_1..n` (-Z into the room, size = screen), `HomeShelf_1..3`, `Garage_1..n` (front -Z). A plain stand-in is built until they exist.
