# Local-only assets (not in git)

To keep GitHub storage small, the **Game Animation Sample** files live only on the developer's Mac.
They are ignored via `.gitignore`; the exact list is in [`gasp_local_files.txt`](gasp_local_files.txt) (1,378 files, about 1.2 GB).

## What is in git vs not
- **In git:** docs, config (`Config/*.ini`, including the sample's gameplay tags and settings), `HollowKin.uproject` (with the sample's plugins), and our own small assets (`BP_Max`, input actions, `IMC_Combat`, the test corridor level).
- **Not in git:** `Content/Blueprints/`, `Content/Characters/UEFN_Mannequin/`, `Content/Audio/`, `Content/Levels/`, `Content/Misc/` and the sample's `IA_*`/`IMC_Sandbox` input files.
  `BP_Max` is a child of the sample's `SandboxCharacter_CMC`, so it will not load without them.

## Restoring on another machine
1. In the Epic Games Launcher, get **Game Animation Sample** (free, Fab, by Epic Games) and create the project for UE 5.8.
2. Copy the files named in `gasp_local_files.txt` from that project's `Content/` into `HollowKin/Content/`, keeping the same relative paths:
   ```bash
   cd <GameAnimationSample>/Content
   sed 's#^HollowKin/Content/##' <repo>/docs/gasp_local_files.txt | rsync -a --files-from=- . <repo>/HollowKin/Content/
   ```
3. Restart the editor so the plugins and gameplay tags load.

## Back-ups
Anything not in git exists only on this Mac. Keep a Time Machine (or similar) back-up.

## Fab packs (local-only, from the developer's Fab library)
Installed into `HollowKin/Content/<PackFolder>/` from inside the editor (`FabToolset` → `InstallFabListing`, or Window → Fab → Add to Project). They are ignored by the Content allow-list in `.gitignore`.
Used by the slice right now: **Horror Ambient Sound Effects Pack_01** (`HorrorAmbientSFX`, room ambience), **Horror Music - Free Starter Kit** (music bed + menu theme), **Interface & Item Sounds Pack** (pickup/breaker/hint sounds). The sound waves listed in `tools/unreal_mcp/build_slice.py`-era scripts were set to *Looping* locally; re-set `bLooping` after reinstalling.
Also used now: **M1911 (FREE)** (`M1911`, pistol mesh), **Modern Pistols SFX** (`MW_Pistol_SK`, fire/reload), **Essential Footsteps SFX** (`Essential_Foosteps_SK`), **NEON WEX Free Muzzle Flash** (`NW_MuzzleFX`), **Save Room (Music Pack)** (`Save_Room_Music`, C3), **Realistic Starter VFX Vol 2** (impacts, drips, steam, sparks), **Table Lamp**, **Military Radio** (props), **Dead Bodies Sitting & Lying Poses** (`DeadBodies_Poses_nikoff`), **Warning signs decals Vol. 1** (`FD_WarningSigns_V1`). Installed, not used yet: Free Interaction Animation (lever/door anims), FREE Dramatic Death, Misc Props UB (`UnrealBucket`, swords only).
Also used now: **Horror Hospital** (`Horror_Hospital`, wall/floor/ceiling textures via `MI_HK_*`), **Kid Chalk Drawing** (`Kid_Chalk_Drawing`). Queued (may still be downloading): Sun/Cloud Chalk Drawing, Fog Area. Not re-queued yet: Survival Character, Car Chalk Drawing, Drip Streak + Dust Smudge Alpha, CCTV camera, flat icons, Glitch Noises, InfinitelyCloseNightmare, LAMENT, Essential Ambience SFX.

## Added 2026-11-25
- **Tactical Soldier Outfit for MetaHuman (UE 5.6+)** (Fab, FBX format) → `Content/Fab/Tactical_Soldier_Outfit_for_MetaHuman__UE_5_6+_/` (outfit + helmet) and `Content/Fab/Tactical_Soldier_Outfit/` (helmet, belt, sniper). Used by `BP_DeadSoldier`. **Import with the classic FBX importer**: type `Interchange.FeatureFlags.Import.FBX 0` in the editor's Cmd box first — the Interchange importer stalls for 15+ minutes on its bind poses and freezes the editor.
- **Sci-Fi Military Character** (free, Fab) → `Content/SciFiCharacter/`. Fallback soldier look; not used yet.

## Added 2026-11-29 (all free; install with `tools/unreal_mcp/fab_install.py <listingId>[:format]`, mid quality)
Megascans (glTF, into `Content/Fab/Megascans/...`): trash bag pack `e735f250-bc37-42bc-9828-0af395974b77`, white trash bag
`b4291ddf-a909-4e9c-87ca-e6b4a0d4e27d`, cardboard boxes pack `d25a77d4-2dbf-43f4-b3b2-551ed549b66d`, used cardboard box
`5a289a45-3e58-4087-8b54-ce8848a0f204`, wooden pallet `2f378c98-78f4-49cc-a45d-97b9b536efd6`, pallet with tarp
`90893ea5-4909-4694-9e1b-416162109836`, painted pipes kit `e06da93a-109c-4271-b289-60a6d10a8495`, electrical boxes
`ff612f42-a707-4412-96b3-7f09748952c3`; decals: leakage `222f00a8-11a2-4e82-b429-d40d836de0c7`, industrial leak 02
`ff00c083-8e31-435e-8dfc-6b2c4528eea3`, concrete leakage `ba8bf17b-d5eb-47fc-a442-62a08022848b`, dirt
`da059d0b-6fcd-44fc-b48c-9e308fb00f08`, paper grime `0bd0c407-eda8-428a-92e5-35ef65cbdadf`, old paper
`0da3bc40-da19-44bc-9bad-f1a5c1a4e5e5`, drain cover `a0fcb294-ccc3-41d4-9e97-bc801d0976f6`.
Packs: Simple Water Puddles `5718b8ac-27f7-4741-85ba-2cff7bf2f77d:unreal-engine` (UE_5.6, `JVAD3D_SimpleWaterPuddles`),
Dumpsters `f97598aa-afd2-4b01-95bc-79a2d08b8e5e:unreal-engine` (`dumpsters`), Subway Car (TTC)
`0a3cdd5d-775d-4de5-ad37-28637527ba49:fbx`, Carousel (Crop3d) `ed3896a4-a964-4293-88fb-1f6d966a06f9:glb` (flashback sets).
Pending: Dekogon City Subway Train Modular is a complete project (create it for UE 5.7 in the launcher, then migrate).
