// Sections and labels for the controls sheet, in the order of the game's menus.
// The section id's prefix says which preset a section is read from: gen-, ship-, srv- or foot-.
// Each line: binding name | label | optional search aliases, comma separated.
// A binding that isn't bound is left out of the sheet. A bound one missing here stops the build.
export const groups = [
  ['gen-interface', 'General: Interface', `
UI_Up|Interface up
UI_Down|Interface down
UI_Left|Interface left
UI_Right|Interface right
UI_Select|Interface select
UI_Back|Interface back
UI_Toggle|Interface toggle
CycleNextPanel|Next panel tab
CyclePreviousPanel|Previous panel tab
CycleNextPage|Next page
CyclePreviousPage|Previous page`],
  ['gen-headlook', 'General: Headlook', `
HeadLookToggle|Headlook on or off|Look around
HeadLookPitchUp|Look up
HeadLookPitchDown|Look down
HeadLookYawLeft|Look left
HeadLookYawRight|Look right`],
  ['gen-galaxy-map', 'General: Galaxy map', `
CamPitchAxis|Map pitch (axis)
CamPitchUp|Map pitch up
CamPitchDown|Map pitch down
CamYawAxis|Map yaw (axis)
CamYawLeft|Map yaw left
CamYawRight|Map yaw right
CamTranslateYAxis|Map move forward or back (axis)
CamTranslateForward|Map move forward
CamTranslateBackward|Map move back
CamTranslateXAxis|Map move left or right (axis)
CamTranslateLeft|Map move left
CamTranslateRight|Map move right
CamTranslateUp|Map move up
CamTranslateDown|Map move down
CamTranslateZHold|Map move up or down (hold)
CamZoomIn|Map zoom in
CamZoomOut|Map zoom out
GalaxyMapHome|Map back to current system|Home`],
  ['gen-camera', 'General: Camera suite', `
PhotoCameraToggle|Camera suite on or off|Photo mode,Screenshot camera
VanityCameraScrollLeft|Previous camera
VanityCameraScrollRight|Next camera
VanityCameraOne|Camera 1
VanityCameraTwo|Camera 2
VanityCameraThree|Camera 3
VanityCameraFour|Camera 4
VanityCameraFive|Camera 5
VanityCameraSix|Camera 6
VanityCameraSeven|Camera 7
VanityCameraEight|Camera 8
VanityCameraNine|Camera 9
VanityCameraTen|Camera 10
ToggleFreeCam|Free camera on or off
FreeCamToggleHUD|Free camera: hide or show HUD
FreeCamSpeedInc|Free camera faster
FreeCamSpeedDec|Free camera slower
MoveFreeCamY|Free camera forward or back (axis)
MoveFreeCamForward|Free camera forward
MoveFreeCamBackwards|Free camera back
MoveFreeCamX|Free camera left or right (axis)
MoveFreeCamLeft|Free camera left
MoveFreeCamRight|Free camera right
MoveFreeCamZ|Free camera up or down (axis)
MoveFreeCamUp|Free camera up
MoveFreeCamDown|Free camera down
PitchCamera|Free camera pitch (axis)
YawCamera|Free camera yaw (axis)
RollCamera|Free camera roll (axis)
RollCameraLeft|Free camera roll left
RollCameraRight|Free camera roll right
ToggleRotationLock|Rotation lock on or off
FixCameraRelativeToggle|Fix camera to ship
FixCameraWorldToggle|Fix camera in space
FreeCamZoomIn|Free camera zoom in
FreeCamZoomOut|Free camera zoom out
FStopDec|Decrease f-stop|Aperture,Depth of field
FStopInc|Increase f-stop|Aperture,Depth of field
ToggleAdvanceMode|Advanced camera mode on or off
QuitCamera|Quit camera`],
  ['gen-holo-me-store', 'General: Holo-Me and store', `
CommanderCreator_Undo|Holo-Me undo
CommanderCreator_Redo|Holo-Me redo
CommanderCreator_Rotation_MouseToggle|Holo-Me rotate with mouse
CommanderCreator_Rotation|Holo-Me rotate (axis)
StoreEnableRotation|Store rotate with mouse
StorePitchCamera|Store camera pitch (axis)
StoreYawCamera|Store camera yaw (axis)
StoreCamZoomIn|Store zoom in
StoreCamZoomOut|Store zoom out
StoreToggle|Store preview toggle`],
  ['gen-colonisation', 'General: Colony placement', `
PlaceSettlement|Place construction|Colonisation
ChangeConstructionOption|Change construction option
RotateSettlement|Rotate construction (axis)
RotateSettlementLeft|Rotate construction left
RotateSettlementRight|Rotate construction right
MovePlacementCamY|Placement camera forward or back (axis)
MovePlacementCamForward|Placement camera forward
MovePlacementCamBackwards|Placement camera back
MovePlacementCamX|Placement camera left or right (axis)
MovePlacementCamLeft|Placement camera left
MovePlacementCamRight|Placement camera right
MovePlacementCamZ|Placement camera up or down (axis)
MovePlacementCamUp|Placement camera up
MovePlacementCamDown|Placement camera down
PitchPlacementCamera|Placement camera pitch (axis)
YawPlacementCamera|Placement camera yaw (axis)
PlacementCamSpeedInc|Placement camera faster
PlacementCamSpeedDec|Placement camera slower
ExitSettlementPlacementCamera|Exit placement camera`],

  ['ship-rotation', 'Ship: Flight rotation', `
YawAxisRaw|Yaw (axis)
YawLeftButton|Yaw left
YawRightButton|Yaw right
RollAxisRaw|Roll (axis)
RollLeftButton|Roll left
RollRightButton|Roll right
PitchAxisRaw|Pitch (axis)
PitchUpButton|Pitch up
PitchDownButton|Pitch down`],
  ['ship-thrust', 'Ship: Flight thrust', `
LateralThrustRaw|Lateral thrust (axis)
LeftThrustButton|Thrust left
RightThrustButton|Thrust right
VerticalThrustRaw|Vertical thrust (axis)
UpThrustButton|Thrust up
DownThrustButton|Thrust down
ForwardThrustButton|Thrust forward
BackwardThrustButton|Thrust back`],
  ['ship-throttle', 'Ship: Throttle', `
ThrottleAxis|Throttle (axis)
ForwardKey|Increase throttle
BackwardKey|Decrease throttle
SetSpeedZero|Throttle 0%|Stop,All stop
SetSpeed25|Throttle 25%
SetSpeed50|Throttle 50%
SetSpeed75|Throttle 75%|Blue zone
SetSpeed100|Throttle 100%|Full speed`],
  ['ship-flight-misc', 'Ship: Flight miscellaneous', `
ToggleFlightAssist|Flight assist off|FA off
UseBoostJuice|Boost
HyperSuperCombination|Frame shift drive (jump or supercruise)|FSD,Jump
Supercruise|Supercruise|FSD
Hyperspace|Hyperspace jump|FSD,Jump`],
  ['ship-targeting', 'Ship: Targeting', `
SelectTarget|Select target ahead
CycleNextTarget|Next target
CyclePreviousTarget|Previous target
SelectHighestThreat|Highest threat
CycleNextHostileTarget|Next hostile
CyclePreviousHostileTarget|Previous hostile
TargetWingman0|Select wingman 1|Wing
TargetWingman1|Select wingman 2|Wing
TargetWingman2|Select wingman 3|Wing
SelectTargetsTarget|Select wingman's target|Wing
WingNavLock|Wingman nav lock|Wing,Follow wingman
CycleNextSubsystem|Next subsystem
CyclePreviousSubsystem|Previous subsystem
TargetNextRouteSystem|Next system in route|Plotted route`],
  ['ship-weapons', 'Ship: Weapons', `
PrimaryFire|Primary fire|Fire group
SecondaryFire|Secondary fire|Fire group
CycleFireGroupNext|Next fire group
CycleFireGroupPrevious|Previous fire group
DeployHardpointToggle|Deploy hardpoints|Weapons out`],
  ['ship-cooling-defence', 'Ship: Cooling and defence', `
ToggleButtonUpInput|Silent running
DeployHeatSink|Heat sink
UseShieldCell|Shield cell bank|SCB
FireChaffLauncher|Chaff
TriggerFieldNeutraliser|Shutdown field neutraliser|Thargoid
ChargeECM|ECM|Electronic countermeasure`],
  ['ship-power', 'Ship: Power distribution', `
IncreaseEnginesPower|Pip to engines|Pips,ENG
IncreaseWeaponsPower|Pip to weapons|Pips,WEP
IncreaseSystemsPower|Pip to systems|Pips,SYS
ResetPowerDistribution|Balance power|Pips,Reset pips`],
  ['ship-systems', 'Ship: Ship systems', `
LandingGearToggle|Landing gear
ToggleCargoScoop|Cargo scoop
ShipSpotLightToggle|Ship lights|Headlights
NightVisionToggle|Night vision`],
  ['ship-modes', 'Ship: Panels and mode switches', `
UIFocus|UI focus
FocusLeftPanel|Target panel (left)|External panel,Navigation
FocusCommsPanel|Comms panel (top)
QuickCommsPanel|Quick comms|Chat
FocusRadarPanel|Role panel (bottom)
FocusRightPanel|Systems panel (right)|Internal panel
GalaxyMapOpen|Galaxy map
SystemMapOpen|System map
PlayerHUDModeToggle|Switch HUD mode|Analysis mode,Combat mode
ExplorationFSSEnter|Full spectrum scanner|FSS
HMDReset|Reset headset orientation|VR`],
  ['ship-fss', 'Ship: Full spectrum scanner', `
ExplorationFSSCameraPitch|FSS pitch (axis)
ExplorationFSSCameraPitchIncreaseButton|FSS pitch up
ExplorationFSSCameraPitchDecreaseButton|FSS pitch down
ExplorationFSSCameraYaw|FSS yaw (axis)
ExplorationFSSCameraYawDecreaseButton|FSS yaw left
ExplorationFSSCameraYawIncreaseButton|FSS yaw right
ExplorationFSSZoomIn|FSS zoom in
ExplorationFSSZoomOut|FSS zoom out
ExplorationFSSRadioTuningX_Decrease|FSS tune left|Frequency
ExplorationFSSRadioTuningX_Increase|FSS tune right|Frequency
ExplorationFSSTarget|FSS target signal
ExplorationFSSDiscoveryScan|FSS discovery scan|Honk
ExplorationFSSQuit|Leave FSS`],
  ['ship-dss', 'Ship: Detailed surface scanner', `
ExplorationSAAChangeScannedAreaViewToggle|DSS change view|Probes,Mapping
ExplorationSAANextGenus|DSS next genus|Exobiology
ExplorationSAAPreviousGenus|DSS previous genus|Exobiology
SAAThirdPersonYawAxisRaw|DSS yaw (axis)
SAAThirdPersonPitchAxisRaw|DSS pitch (axis)
SAAThirdPersonFovInButton|DSS zoom in
SAAThirdPersonFovOutButton|DSS zoom out
ExplorationSAAExitThirdPerson|Leave DSS`],
  ['ship-multicrew', 'Ship: Multi-crew', `
MultiCrewToggleMode|Multi-crew switch mode
MultiCrewPrimaryFire|Multi-crew primary fire
MultiCrewSecondaryFire|Multi-crew secondary fire
MultiCrewThirdPersonYawLeftButton|Multi-crew look left
MultiCrewThirdPersonYawRightButton|Multi-crew look right
MultiCrewThirdPersonPitchUpButton|Multi-crew look up
MultiCrewThirdPersonPitchDownButton|Multi-crew look down`],
  ['ship-fighter-orders', 'Ship: Fighter orders', `
OrderRequestDock|Fighter: request dock
OrderDefensiveBehaviour|Fighter: defend
OrderAggressiveBehaviour|Fighter: engage at will
OrderFocusTarget|Fighter: attack my target
OrderHoldFire|Fighter: hold fire
OrderHoldPosition|Fighter: hold position
OrderFollow|Fighter: follow me`],

  ['srv-driving', 'SRV: Driving', `
SteeringAxis|Steering (axis)
BuggyRollAxisRaw|SRV roll (axis)
BuggyPitchAxis|SRV pitch (axis)
IncreaseSpeedButtonPartial|Accelerate (axis)
DecreaseSpeedButtonPartial|Brake or reverse (axis)
AutoBreakBuggyButton|Handbrake
VerticalThrustersButton|Vertical thrusters|Jump
ToggleDriveAssist|Drive assist`],
  ['srv-weapons', 'SRV: Targeting and weapons', `
SelectTarget_Buggy|SRV select target
BuggyPrimaryFireButton|SRV primary fire
BuggySecondaryFireButton|SRV secondary fire
BuggyCycleFireGroupNext|SRV next fire group
BuggyCycleFireGroupPrevious|SRV previous fire group
ToggleBuggyTurretButton|Turret mode
BuggyTurretYawAxisRaw|Turret yaw (axis)
BuggyTurretYawLeftButton|Turret left
BuggyTurretYawRightButton|Turret right
BuggyTurretPitchAxisRaw|Turret pitch (axis)
BuggyTurretPitchUpButton|Turret up
BuggyTurretPitchDownButton|Turret down`],
  ['srv-power', 'SRV: Power distribution', `
IncreaseEnginesPower_Buggy|SRV pip to engines|Pips
IncreaseWeaponsPower_Buggy|SRV pip to weapons|Pips
IncreaseSystemsPower_Buggy|SRV pip to systems|Pips
ResetPowerDistribution_Buggy|SRV balance power|Pips`],
  ['srv-misc', 'SRV: Systems and panels', `
HeadlightsBuggyButton|SRV headlights|Lights
ToggleCargoScoop_Buggy|SRV cargo scoop
RecallDismissShip|Recall or dismiss ship
FocusLeftPanel_Buggy|SRV target panel (left)
FocusCommsPanel_Buggy|SRV comms panel (top)
QuickCommsPanel_Buggy|SRV quick comms|Chat
FocusRadarPanel_Buggy|SRV role panel (bottom)
FocusRightPanel_Buggy|SRV systems panel (right)
PlayerHUDModeToggle_Buggy|SRV switch HUD mode|Analysis mode
OpenCodexGoToDiscovery_Buggy|Codex: go to discovery
PhotoCameraToggle_Buggy|SRV camera suite|Photo mode`],

  ['foot-movement', 'On foot: Movement', `
HumanoidForwardAxis|Walk forward or back (axis)
HumanoidStrafeAxis|Strafe (axis)
HumanoidRotateAxis|Turn (axis)
HumanoidPitchAxis|Look up or down (axis)
HumanoidSprintButton|Sprint|Run
HumanoidCrouchButton|Crouch
HumanoidJumpButton|Jump|Jetpack`],
  ['foot-combat', 'On foot: Combat', `
HumanoidPrimaryFireButton|Fire|Shoot
HumanoidZoomButton|Aim down sights|Zoom
HumanoidReloadButton|Reload
HumanoidThrowGrenadeButton|Throw grenade
HumanoidSelectPrimaryWeaponButton|Primary weapon
HumanoidSelectSecondaryWeaponButton|Secondary weapon
HumanoidSelectNextWeaponButton|Next weapon
HumanoidHideWeaponButton|Holster weapon
HumanoidToggleShieldsButton|Suit shields
HumanoidHealthPack|Use medkit|Health
HumanoidBattery|Use energy cell|Battery`],
  ['foot-tools', 'On foot: Tools and items', `
HumanoidSwitchToSuitTool|Suit tool|Genetic sampler,Arc cutter
HumanoidSwitchToRechargeTool|Energylink|Recharge tool
HumanoidSwitchToCompAnalyser|Profile analyser
HumanoidToggleToolModeButton|Tool mode
HumanoidToggleFlashlightButton|Torch|Flashlight,Light
HumanoidItemWheelButton|Item wheel
HumanoidUtilityWheelCycleMode|Item wheel next mode
HumanoidItemWheelButton_XAxis|Item wheel left or right (axis)
HumanoidItemWheelButton_YAxis|Item wheel up or down (axis)`],
  ['foot-interaction', 'On foot: Interaction', `
HumanoidPrimaryInteractButton|Interact|Use,Pick up
HumanoidSecondaryInteractButton|Secondary interact
HumanoidOpenAccessPanelButton|Access panel
HumanoidToggleMissionHelpPanelButton|Mission help panel
HumanoidConflictContextualUIButton|Conflict zone panel
HumanoidClearAuthorityLevel|Clear authority level
QuickCommsPanel_Humanoid|On-foot quick comms|Chat
PhotoCameraToggle_Humanoid|On-foot camera suite|Photo mode`],
  ['foot-emotes', 'On foot: Emotes', `
HumanoidEmoteSlot1|Emote 1
HumanoidEmoteSlot2|Emote 2
HumanoidEmoteSlot3|Emote 3
HumanoidEmoteSlot4|Emote 4
HumanoidEmoteSlot5|Emote 5
HumanoidEmoteSlot6|Emote 6
HumanoidEmoteSlot7|Emote 7
HumanoidEmoteSlot8|Emote 8`],
];
