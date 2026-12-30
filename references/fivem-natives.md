# FiveM audio native index

[Choose a playback path](fivem-routing.md) first. Search this page for a name, old alias or hexadecimal hash. Follow the hash to check current arguments, examples and build notes. A name in this index does not establish support on a particular client. Unnamed hashes are for identification only.

This snapshot covers all 276 entries in the GTA AUDIO namespace, plus selected related calls from other namespaces. CFX client and server entries can have the same spelling as a GTA native with a different signature. GTA network voice state and FiveM Mumble serve different purposes. Interior queries help identify the listener and room. They do not prove acoustic connectivity.

Source identifiers and API sides come from the Cfx.re [GTA native feed](https://runtime.fivem.net/doc/natives.json) and [CFX feed](https://runtime.fivem.net/doc/natives_cfx.json). To refresh, compare the AUDIO hash set, then recheck other groups against the [live reference](https://docs.fivem.net/natives/). Keep changed names as aliases when the feed lists them.

- [Alarms, phone and dispatch](#alarms-phone-and-dispatch) (15)
- [Banks and script registration](#banks-and-script-registration) (18)
- [CFX vehicles and interior context](#cfx-vehicles-and-interior-context) (26)
- [CFX voice and submixes](#cfx-voice-and-submixes) (40)
- [Cinematics and sync](#cinematics-and-sync) (12)
- [Dialogue and speech](#dialogue-and-speech) (52)
- [GTA network voice state](#gta-network-voice-state) (24)
- [Music events and beats](#music-events-and-beats) (14)
- [Other game audio](#other-game-audio) (15)
- [Peds, animals and movement](#peds-animals-and-movement) (14)
- [Radio and stations](#radio-and-stations) (44)
- [Related GTA calls](#related-gta-calls) (17)
- [Scenes and emitters](#scenes-and-emitters) (18)
- [Scripted sounds and IDs](#scripted-sounds-and-ids) (13)
- [Streams](#streams) (13)
- [Unnamed hashes](#unnamed-hashes) (19)
- [Vehicles and sirens](#vehicles-and-sirens) (29)

## Alarms, phone and dispatch

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `CANCEL_ALL_POLICE_REPORTS` / `_DISABLE_POLICE_REPORTS` / `_CANCEL_CURRENT_POLICE_REPORT` | AUDIO | client | [0xB4F90FAF7670B16F](https://docs.fivem.net/natives/?_0xB4F90FAF7670B16F) |
| `FREEZE_MICROPHONE` | AUDIO | client | [0xD57AAAE0E2214D11](https://docs.fivem.net/natives/?_0xD57AAAE0E2214D11) |
| `IS_ALARM_PLAYING` | AUDIO | client | [0x226435CB96CCFC8C](https://docs.fivem.net/natives/?_0x226435CB96CCFC8C) |
| `IS_MISSION_NEWS_STORY_UNLOCKED` / `GET_NUMBER_OF_PASSENGER_VOICE_VARIATIONS` | AUDIO | client | [0x66E49BF55B4B1874](https://docs.fivem.net/natives/?_0x66E49BF55B4B1874) |
| `IS_MOBILE_INTERFERENCE_ACTIVE` | AUDIO | client | [0xC8B1B2425604CDD0](https://docs.fivem.net/natives/?_0xC8B1B2425604CDD0) |
| `IS_MOBILE_PHONE_CALL_ONGOING` | AUDIO | client | [0x7497D2CE2C30D24C](https://docs.fivem.net/natives/?_0x7497D2CE2C30D24C) |
| `OVERRIDE_MICROPHONE_SETTINGS` / `_OVERRIDE_MICROPHONE_SETTINGS` | AUDIO | client | [0x75773E11BA459E90](https://docs.fivem.net/natives/?_0x75773E11BA459E90) |
| `PLAY_POLICE_REPORT` | AUDIO | client | [0xDFEBD56D9BD1EB16](https://docs.fivem.net/natives/?_0xDFEBD56D9BD1EB16) |
| `PREPARE_ALARM` | AUDIO | client | [0x9D74AE343DB65533](https://docs.fivem.net/natives/?_0x9D74AE343DB65533) |
| `SET_MICROPHONE_POSITION` | AUDIO | client | [0xB6AE90EDDE95C762](https://docs.fivem.net/natives/?_0xB6AE90EDDE95C762) |
| `SET_PLAYER_VEHICLE_ALARM_AUDIO_ACTIVE` | AUDIO | client | [0x6FDDAD856E36988A](https://docs.fivem.net/natives/?_0x6FDDAD856E36988A) |
| `START_ALARM` | AUDIO | client | [0x0355EF116C4C97B2](https://docs.fivem.net/natives/?_0x0355EF116C4C97B2) |
| `STOP_ALARM` | AUDIO | client | [0xA1CADDCD98415A41](https://docs.fivem.net/natives/?_0xA1CADDCD98415A41) |
| `STOP_ALL_ALARMS` | AUDIO | client | [0x2F794A877ADD4C92](https://docs.fivem.net/natives/?_0x2F794A877ADD4C92) |
| `UNLOCK_MISSION_NEWS_STORY` | AUDIO | client | [0xB165AB7C248B2DC1](https://docs.fivem.net/natives/?_0xB165AB7C248B2DC1) |

## Banks and script registration

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `HAS_LOADED_MP_DATA_SET` / `_HAS_MULTIPLAYER_AUDIO_DATA_LOADED` | AUDIO | client | [0x544810ED9DB6BBE6](https://docs.fivem.net/natives/?_0x544810ED9DB6BBE6) |
| `HAS_LOADED_SP_DATA_SET` / `_HAS_MULTIPLAYER_AUDIO_DATA_UNLOADED` | AUDIO | client | [0x5B50ABB1FE3746F4](https://docs.fivem.net/natives/?_0x5B50ABB1FE3746F4) |
| `HINT_AMBIENT_AUDIO_BANK` | AUDIO | client | [0x8F8C0E370AE62F5C](https://docs.fivem.net/natives/?_0x8F8C0E370AE62F5C) |
| `HINT_MISSION_AUDIO_BANK` | AUDIO | client | [0x40763EA7B9B783E7](https://docs.fivem.net/natives/?_0x40763EA7B9B783E7) |
| `HINT_SCRIPT_AUDIO_BANK` | AUDIO | client | [0xFB380A29641EC31A](https://docs.fivem.net/natives/?_0xFB380A29641EC31A) |
| `PRELOAD_VEHICLE_AUDIO_BANK` / `_PRELOAD_VEHICLE_AUDIO` | AUDIO | client | [0xCA4CEA6AE0000A7E](https://docs.fivem.net/natives/?_0xCA4CEA6AE0000A7E) |
| `REGISTER_SCRIPT_WITH_AUDIO` | AUDIO | client | [0xC6ED9D5092438D91](https://docs.fivem.net/natives/?_0xC6ED9D5092438D91) |
| `RELEASE_AMBIENT_AUDIO_BANK` | AUDIO | client | [0x65475A218FFAA93D](https://docs.fivem.net/natives/?_0x65475A218FFAA93D) |
| `RELEASE_MISSION_AUDIO_BANK` | AUDIO | client | [0x0EC92A1BF0857187](https://docs.fivem.net/natives/?_0x0EC92A1BF0857187) |
| `RELEASE_NAMED_SCRIPT_AUDIO_BANK` | AUDIO | client | [0x77ED170667F50170](https://docs.fivem.net/natives/?_0x77ED170667F50170) |
| `RELEASE_SCRIPT_AUDIO_BANK` | AUDIO | client | [0x7A2D8AD0A9EB9C3F](https://docs.fivem.net/natives/?_0x7A2D8AD0A9EB9C3F) |
| `REQUEST_AMBIENT_AUDIO_BANK` | AUDIO | client | [0xFE02FFBED8CA9D99](https://docs.fivem.net/natives/?_0xFE02FFBED8CA9D99) |
| `REQUEST_MISSION_AUDIO_BANK` | AUDIO | client | [0x7345BDD95E62E0F2](https://docs.fivem.net/natives/?_0x7345BDD95E62E0F2) |
| `REQUEST_SCRIPT_AUDIO_BANK` | AUDIO | client | [0x2F844A8B08D76685](https://docs.fivem.net/natives/?_0x2F844A8B08D76685) |
| `REQUEST_TENNIS_BANKS` / `_SET_PED_TALK` | AUDIO | client | [0x4ADA3F19BE4A6047](https://docs.fivem.net/natives/?_0x4ADA3F19BE4A6047) |
| `SET_AUDIO_SCRIPT_CLEANUP_TIME` | AUDIO | client | [0xA5F377B175A699C5](https://docs.fivem.net/natives/?_0xA5F377B175A699C5) |
| `UNREGISTER_SCRIPT_WITH_AUDIO` | AUDIO | client | [0xA8638BE228D4751A](https://docs.fivem.net/natives/?_0xA8638BE228D4751A) |
| `UNREQUEST_TENNIS_BANKS` | AUDIO | client | [0x0150B6FF25A9E2E5](https://docs.fivem.net/natives/?_0x0150B6FF25A9E2E5) |

## CFX vehicles and interior context

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `GET_INTERIOR_PORTAL_CORNER_POSITION` | CFX | client | [0xF772BB2C](https://docs.fivem.net/natives/?_0xF772BB2C) |
| `GET_INTERIOR_PORTAL_COUNT` | CFX | client | [0xD05BB8B1](https://docs.fivem.net/natives/?_0xD05BB8B1) |
| `GET_INTERIOR_PORTAL_ENTITY_ARCHETYPE` | CFX | client | [0x9A0E1700](https://docs.fivem.net/natives/?_0x9A0E1700) |
| `GET_INTERIOR_PORTAL_ENTITY_COUNT` | CFX | client | [0xC68021B](https://docs.fivem.net/natives/?_0xC68021B) |
| `GET_INTERIOR_PORTAL_ENTITY_FLAG` | CFX | client | [0x9DA2E811](https://docs.fivem.net/natives/?_0x9DA2E811) |
| `GET_INTERIOR_PORTAL_ENTITY_POSITION` | CFX | client | [0x9B7AB83C](https://docs.fivem.net/natives/?_0x9B7AB83C) |
| `GET_INTERIOR_PORTAL_ENTITY_ROTATION` | CFX | client | [0x9F9CEB63](https://docs.fivem.net/natives/?_0x9F9CEB63) |
| `GET_INTERIOR_PORTAL_FLAG` | CFX | client | [0xC74DA47C](https://docs.fivem.net/natives/?_0xC74DA47C) |
| `GET_INTERIOR_PORTAL_ROOM_FROM` | CFX | client | [0xAA9C141D](https://docs.fivem.net/natives/?_0xAA9C141D) |
| `GET_INTERIOR_PORTAL_ROOM_TO` | CFX | client | [0x3F47F0E8](https://docs.fivem.net/natives/?_0x3F47F0E8) |
| `GET_INTERIOR_ROOM_COUNT` | CFX | client | [0xA2737C2C](https://docs.fivem.net/natives/?_0xA2737C2C) |
| `GET_INTERIOR_ROOM_EXTENTS` | CFX | client | [0xF9E795DD](https://docs.fivem.net/natives/?_0xF9E795DD) |
| `GET_INTERIOR_ROOM_FLAG` | CFX | client | [0x6B7AF743](https://docs.fivem.net/natives/?_0x6B7AF743) |
| `GET_INTERIOR_ROOM_INDEX_BY_HASH` | CFX | client | [0xE0EE05F8](https://docs.fivem.net/natives/?_0xE0EE05F8) |
| `GET_INTERIOR_ROOM_NAME` | CFX | client | [0x11755DF2](https://docs.fivem.net/natives/?_0x11755DF2) |
| `GET_INTERIOR_ROOM_TIMECYCLE` | CFX | client | [0x82BA3F88](https://docs.fivem.net/natives/?_0x82BA3F88) |
| `GET_VEHICLE_ALARM_TIME_LEFT` | CFX | client | [0xC62AAC98](https://docs.fivem.net/natives/?_0xC62AAC98) |
| `GET_VEHICLE_HORN_TYPE` | CFX | server | [0xDEA49773](https://docs.fivem.net/natives/?_0xDEA49773) |
| `GET_VEHICLE_RADIO_STATION_INDEX` | CFX | server | [0x57037960](https://docs.fivem.net/natives/?_0x57037960) |
| `IS_VEHICLE_ALARM_SET` | CFX | client | [0xDC921211](https://docs.fivem.net/natives/?_0xDC921211) |
| `IS_VEHICLE_SIREN_ON` | CFX | server | [0x25EB5873](https://docs.fivem.net/natives/?_0x25EB5873) |
| `OVERRIDE_REACTION_TO_VEHICLE_SIREN` | CFX | client | [0x3F3EB3F7](https://docs.fivem.net/natives/?_0x3F3EB3F7) |
| `SET_EMITTER_PROBE_LENGTH` | CFX | client | [0x8AA1F3C2](https://docs.fivem.net/natives/?_0x8AA1F3C2) |
| `SET_REACTION_TO_VEHICLE_SIREN_DISABLED` / `SET_REACTION_TO_VEHICLE_WITH_SIREN_DISABLED` | CFX | client | [0x8C3EC64F](https://docs.fivem.net/natives/?_0x8C3EC64F) |
| `SET_VEHICLE_ALARM` | CFX | server | [0x24877D84](https://docs.fivem.net/natives/?_0x24877D84) |
| `SET_VEHICLE_ALARM_TIME_LEFT` | CFX | client | [0xC108EE6F](https://docs.fivem.net/natives/?_0xC108EE6F) |

## CFX voice and submixes

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `ADD_AUDIO_SUBMIX_OUTPUT` | CFX | client | [0xAC6E290D](https://docs.fivem.net/natives/?_0xAC6E290D) |
| `CREATE_AUDIO_SUBMIX` | CFX | client | [0x658D2BC8](https://docs.fivem.net/natives/?_0x658D2BC8) |
| `MUMBLE_ADD_VOICE_CHANNEL_LISTEN` | CFX | client | [0xC79F44BF](https://docs.fivem.net/natives/?_0xC79F44BF) |
| `MUMBLE_ADD_VOICE_TARGET_CHANNEL` | CFX | client | [0x4D386C9E](https://docs.fivem.net/natives/?_0x4D386C9E) |
| `MUMBLE_ADD_VOICE_TARGET_PLAYER` | CFX | client | [0x32C5355A](https://docs.fivem.net/natives/?_0x32C5355A) |
| `MUMBLE_ADD_VOICE_TARGET_PLAYER_BY_SERVER_ID` | CFX | client | [0x25F2B65F](https://docs.fivem.net/natives/?_0x25F2B65F) |
| `MUMBLE_CLEAR_VOICE_CHANNEL` | CFX | client | [0xBF847807](https://docs.fivem.net/natives/?_0xBF847807) |
| `MUMBLE_CLEAR_VOICE_TARGET` | CFX | client | [0x8555DCBA](https://docs.fivem.net/natives/?_0x8555DCBA) |
| `MUMBLE_CLEAR_VOICE_TARGET_CHANNELS` | CFX | client | [0x5EA72E76](https://docs.fivem.net/natives/?_0x5EA72E76) |
| `MUMBLE_CLEAR_VOICE_TARGET_PLAYERS` | CFX | client | [0x912E21DA](https://docs.fivem.net/natives/?_0x912E21DA) |
| `MUMBLE_CREATE_CHANNEL` | CFX | server | [0x262663C5](https://docs.fivem.net/natives/?_0x262663C5) |
| `MUMBLE_DOES_CHANNEL_EXIST` | CFX | client | [0xCC8CA25](https://docs.fivem.net/natives/?_0xCC8CA25) |
| `MUMBLE_GET_TALKER_PROXIMITY` | CFX | client | [0x84E02A32](https://docs.fivem.net/natives/?_0x84E02A32) |
| `MUMBLE_GET_VOICE_CHANNEL_FROM_SERVER_ID` | CFX | client | [0x221C09F1](https://docs.fivem.net/natives/?_0x221C09F1) |
| `MUMBLE_IS_ACTIVE` | CFX | client | [0xE820BC10](https://docs.fivem.net/natives/?_0xE820BC10) |
| `MUMBLE_IS_CONNECTED` | CFX | client | [0xB816370A](https://docs.fivem.net/natives/?_0xB816370A) |
| `MUMBLE_IS_PLAYER_MUTED` | CFX | server | [0x1D5D50C2](https://docs.fivem.net/natives/?_0x1D5D50C2) |
| `MUMBLE_IS_PLAYER_TALKING` | CFX | client | [0x33EEF97F](https://docs.fivem.net/natives/?_0x33EEF97F) |
| `MUMBLE_REMOVE_VOICE_CHANNEL_LISTEN` | CFX | client | [0x231523B7](https://docs.fivem.net/natives/?_0x231523B7) |
| `MUMBLE_REMOVE_VOICE_TARGET_CHANNEL` | CFX | client | [0x268DB867](https://docs.fivem.net/natives/?_0x268DB867) |
| `MUMBLE_REMOVE_VOICE_TARGET_PLAYER` | CFX | client | [0x88CD646F](https://docs.fivem.net/natives/?_0x88CD646F) |
| `MUMBLE_REMOVE_VOICE_TARGET_PLAYER_BY_SERVER_ID` | CFX | client | [0x930BD34B](https://docs.fivem.net/natives/?_0x930BD34B) |
| `MUMBLE_SET_ACTIVE` | CFX | client | [0xD932A3F3](https://docs.fivem.net/natives/?_0xD932A3F3) |
| `MUMBLE_SET_AUDIO_INPUT_DISTANCE` | CFX | client | [0x1B1052E2](https://docs.fivem.net/natives/?_0x1B1052E2) |
| `MUMBLE_SET_AUDIO_INPUT_INTENT` | CFX | client | [0x6383526B](https://docs.fivem.net/natives/?_0x6383526B) |
| `MUMBLE_SET_AUDIO_OUTPUT_DISTANCE` | CFX | client | [0x74C597D9](https://docs.fivem.net/natives/?_0x74C597D9) |
| `MUMBLE_SET_PLAYER_MUTED` | CFX | server | [0xCC6C2EB1](https://docs.fivem.net/natives/?_0xCC6C2EB1) |
| `MUMBLE_SET_SERVER_ADDRESS` | CFX | client | [0xE6EB2CD8](https://docs.fivem.net/natives/?_0xE6EB2CD8) |
| `MUMBLE_SET_SUBMIX_FOR_SERVER_ID` | CFX | client | [0xFE3A3054](https://docs.fivem.net/natives/?_0xFE3A3054) |
| `MUMBLE_SET_TALKER_PROXIMITY` | CFX | client | [0x74E927B0](https://docs.fivem.net/natives/?_0x74E927B0) |
| `MUMBLE_SET_VOICE_CHANNEL` | CFX | client | [0x8737EEE8](https://docs.fivem.net/natives/?_0x8737EEE8) |
| `MUMBLE_SET_VOICE_TARGET` | CFX | client | [0x960A4A95](https://docs.fivem.net/natives/?_0x960A4A95) |
| `MUMBLE_SET_VOLUME_OVERRIDE` | CFX | client | [0x61C309E3](https://docs.fivem.net/natives/?_0x61C309E3) |
| `MUMBLE_SET_VOLUME_OVERRIDE_BY_SERVER_ID` | CFX | client | [0xCE8E25B4](https://docs.fivem.net/natives/?_0xCE8E25B4) |
| `NETWORK_GET_VOICE_PROXIMITY_OVERRIDE_FOR_PLAYER` | CFX | server | [0xFFEEF513](https://docs.fivem.net/natives/?_0xFFEEF513) |
| `SET_AUDIO_SUBMIX_EFFECT_PARAM_FLOAT` | CFX | client | [0x9A209B3C](https://docs.fivem.net/natives/?_0x9A209B3C) |
| `SET_AUDIO_SUBMIX_EFFECT_PARAM_INT` | CFX | client | [0x77FAE2B8](https://docs.fivem.net/natives/?_0x77FAE2B8) |
| `SET_AUDIO_SUBMIX_EFFECT_RADIO_FX` | CFX | client | [0xAAA94D53](https://docs.fivem.net/natives/?_0xAAA94D53) |
| `SET_AUDIO_SUBMIX_OUTPUT_VOLUMES` | CFX | client | [0x825DC0D1](https://docs.fivem.net/natives/?_0x825DC0D1) |
| `SET_PLAYER_TALKING_OVERRIDE` | CFX | client | [0xFC02CAF6](https://docs.fivem.net/natives/?_0xFC02CAF6) |

## Cinematics and sync

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `INIT_SYNCH_SCENE_AUDIO_WITH_ENTITY` / `_SET_SYNCHRONIZED_AUDIO_EVENT_POSITION_THIS_FRAME` | AUDIO | client | [0x950A154B8DAB6185](https://docs.fivem.net/natives/?_0x950A154B8DAB6185) |
| `INIT_SYNCH_SCENE_AUDIO_WITH_POSITION` | AUDIO | client | [0xC8EDE9BDBCCBA6D4](https://docs.fivem.net/natives/?_0xC8EDE9BDBCCBA6D4) |
| `IS_MISSION_COMPLETE_PLAYING` | AUDIO | client | [0x19A30C23F5827F8A](https://docs.fivem.net/natives/?_0x19A30C23F5827F8A) |
| `IS_MISSION_COMPLETE_READY_FOR_UI` | AUDIO | client | [0x6F259F82D873B8B8](https://docs.fivem.net/natives/?_0x6F259F82D873B8B8) |
| `PLAY_MISSION_COMPLETE_AUDIO` | AUDIO | client | [0xB138AAB8A70D3C69](https://docs.fivem.net/natives/?_0xB138AAB8A70D3C69) |
| `PLAY_SYNCHRONIZED_AUDIO_EVENT` | AUDIO | client | [0x8B2FD4560E55DD2D](https://docs.fivem.net/natives/?_0x8B2FD4560E55DD2D) |
| `PREPARE_SYNCHRONIZED_AUDIO_EVENT` | AUDIO | client | [0xC7ABCACA4985A766](https://docs.fivem.net/natives/?_0xC7ABCACA4985A766) |
| `PREPARE_SYNCHRONIZED_AUDIO_EVENT_FOR_SCENE` | AUDIO | client | [0x029FE7CD1B7E2E75](https://docs.fivem.net/natives/?_0x029FE7CD1B7E2E75) |
| `SET_CUTSCENE_AUDIO_OVERRIDE` | AUDIO | client | [0x3B4BF5F0859204D9](https://docs.fivem.net/natives/?_0x3B4BF5F0859204D9) |
| `STOP_CUTSCENE_AUDIO` | AUDIO | client | [0x806058BBDC136E06](https://docs.fivem.net/natives/?_0x806058BBDC136E06) |
| `STOP_SYNCHRONIZED_AUDIO_EVENT` | AUDIO | client | [0x92D6A88E64A94430](https://docs.fivem.net/natives/?_0x92D6A88E64A94430) |
| `_SET_VARIABLE_ON_CUTSCENE_AUDIO` / `GET_PLAYER_HEADSET_SOUND_ALTERNATE` | AUDIO | client | [0xBCC29F935ED07688](https://docs.fivem.net/natives/?_0xBCC29F935ED07688) |

## Dialogue and speech

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `ADD_LINE_TO_CONVERSATION` | AUDIO | client | [0xC5EF963405593646](https://docs.fivem.net/natives/?_0xC5EF963405593646) |
| `ADD_PED_TO_CONVERSATION` | AUDIO | client | [0x95D9F4BC443956E7](https://docs.fivem.net/natives/?_0x95D9F4BC443956E7) |
| `BLOCK_ALL_SPEECH_FROM_PED` | AUDIO | client | [0xF8AD2EED7C47E8FE](https://docs.fivem.net/natives/?_0xF8AD2EED7C47E8FE) |
| `BLOCK_SPEECH_CONTEXT_GROUP` | AUDIO | client | [0xA8A7D434AFB4B97B](https://docs.fivem.net/natives/?_0xA8A7D434AFB4B97B) |
| `CREATE_NEW_SCRIPTED_CONVERSATION` | AUDIO | client | [0xD2C91A0B572AAE56](https://docs.fivem.net/natives/?_0xD2C91A0B572AAE56) |
| `DOES_CONTEXT_EXIST_FOR_THIS_PED` / `_CAN_PED_SPEAK` | AUDIO | client | [0x49B99BF3FDA89A7A](https://docs.fivem.net/natives/?_0x49B99BF3FDA89A7A) |
| `FORCE_PED_PANIC_WALLA` | AUDIO | client | [0x062D5EAD4DA2FA6A](https://docs.fivem.net/natives/?_0x062D5EAD4DA2FA6A) |
| `GET_AMBIENT_VOICE_NAME_HASH` / `_GET_AMBIENT_VOICE_NAME_HASH` | AUDIO | client | [0x5E203DA2BA15D436](https://docs.fivem.net/natives/?_0x5E203DA2BA15D436) |
| `GET_CURRENT_SCRIPTED_CONVERSATION_LINE` | AUDIO | client | [0x480357EE890C295A](https://docs.fivem.net/natives/?_0x480357EE890C295A) |
| `GET_IS_PRELOADED_CONVERSATION_READY` | AUDIO | client | [0xE73364DB90778FFA](https://docs.fivem.net/natives/?_0xE73364DB90778FFA) |
| `GET_VARIATION_CHOSEN_FOR_SCRIPTED_LINE` | AUDIO | client | [0xAA19F5572C38B564](https://docs.fivem.net/natives/?_0xAA19F5572C38B564) |
| `INTERRUPT_CONVERSATION` | AUDIO | client | [0xA018A12E5C5C2FA6](https://docs.fivem.net/natives/?_0xA018A12E5C5C2FA6) |
| `INTERRUPT_CONVERSATION_AND_PAUSE` | AUDIO | client | [0x8A694D7A68F8DC38](https://docs.fivem.net/natives/?_0x8A694D7A68F8DC38) |
| `IS_AMBIENT_SPEECH_DISABLED` | AUDIO | client | [0x932C2D096A2C3FFF](https://docs.fivem.net/natives/?_0x932C2D096A2C3FFF) |
| `IS_AMBIENT_SPEECH_PLAYING` | AUDIO | client | [0x9072C8B49907BFAD](https://docs.fivem.net/natives/?_0x9072C8B49907BFAD) |
| `IS_ANY_POSITIONAL_SPEECH_PLAYING` | AUDIO | client | [0x30CA2EF91D15ADF8](https://docs.fivem.net/natives/?_0x30CA2EF91D15ADF8) |
| `IS_ANY_SPEECH_PLAYING` | AUDIO | client | [0x729072355FA39EC9](https://docs.fivem.net/natives/?_0x729072355FA39EC9) |
| `IS_PED_IN_CURRENT_CONVERSATION` | AUDIO | client | [0x049E937F18F4020C](https://docs.fivem.net/natives/?_0x049E937F18F4020C) |
| `IS_SCRIPTED_CONVERSATION_LOADED` | AUDIO | client | [0xDF0D54BE7A776737](https://docs.fivem.net/natives/?_0xDF0D54BE7A776737) |
| `IS_SCRIPTED_CONVERSATION_ONGOING` | AUDIO | client | [0x16754C556D2EDE3D](https://docs.fivem.net/natives/?_0x16754C556D2EDE3D) |
| `IS_SCRIPTED_SPEECH_PLAYING` | AUDIO | client | [0xCC9AA18DCC7084F4](https://docs.fivem.net/natives/?_0xCC9AA18DCC7084F4) |
| `PAUSE_SCRIPTED_CONVERSATION` | AUDIO | client | [0x8530AD776CD72B12](https://docs.fivem.net/natives/?_0x8530AD776CD72B12) |
| `PLAY_AMBIENT_SPEECH_FROM_POSITION_NATIVE` / `_PLAY_AMBIENT_SPEECH_AT_COORDS` | AUDIO | client | [0xED640017ED337E45](https://docs.fivem.net/natives/?_0xED640017ED337E45) |
| `PLAY_PED_AMBIENT_SPEECH_AND_CLONE_NATIVE` / `_PLAY_AMBIENT_SPEECH2` | AUDIO | client | [0xC6941B4A3A8FBBB9](https://docs.fivem.net/natives/?_0xC6941B4A3A8FBBB9) |
| `PLAY_PED_AMBIENT_SPEECH_NATIVE` / `_PLAY_AMBIENT_SPEECH1` | AUDIO | client | [0x8E04FEDD28D42462](https://docs.fivem.net/natives/?_0x8E04FEDD28D42462) |
| `PLAY_PED_AMBIENT_SPEECH_WITH_VOICE_NATIVE` / `_PLAY_AMBIENT_SPEECH_WITH_VOICE` | AUDIO | client | [0x3523634255FC3318](https://docs.fivem.net/natives/?_0x3523634255FC3318) |
| `PRELOAD_SCRIPT_CONVERSATION` | AUDIO | client | [0x3B3CAD6166916D87](https://docs.fivem.net/natives/?_0x3B3CAD6166916D87) |
| `PRELOAD_SCRIPT_PHONE_CONVERSATION` | AUDIO | client | [0x6004BCB0E226AAEA](https://docs.fivem.net/natives/?_0x6004BCB0E226AAEA) |
| `RESTART_SCRIPTED_CONVERSATION` | AUDIO | client | [0x9AEB285D1818C9AC](https://docs.fivem.net/natives/?_0x9AEB285D1818C9AC) |
| `SET_AMBIENT_VOICE_NAME` | AUDIO | client | [0x6C8065A3B780185B](https://docs.fivem.net/natives/?_0x6C8065A3B780185B) |
| `SET_AMBIENT_VOICE_NAME_HASH` / `_SET_AMBIENT_VOICE_NAME_HASH` | AUDIO | client | [0x9A53DED9921DE990](https://docs.fivem.net/natives/?_0x9A53DED9921DE990) |
| `SET_CONVERSATION_AUDIO_CONTROLLED_BY_ANIM` | AUDIO | client | [0x0B568201DD99F0EB](https://docs.fivem.net/natives/?_0x0B568201DD99F0EB) |
| `SET_CONVERSATION_AUDIO_PLACEHOLDER` | AUDIO | client | [0x61631F5DF50D1C34](https://docs.fivem.net/natives/?_0x61631F5DF50D1C34) |
| `SET_ENTITY_FOR_NULL_CONV_PED` | AUDIO | client | [0x892B6AB8F33606F5](https://docs.fivem.net/natives/?_0x892B6AB8F33606F5) |
| `SET_PED_IS_DRUNK` | AUDIO | client | [0x95D2D383D5396B8A](https://docs.fivem.net/natives/?_0x95D2D383D5396B8A) |
| `SET_PED_RACE_AND_VOICE_GROUP` | AUDIO | client | [0x1B7ABE26CBCBF8C7](https://docs.fivem.net/natives/?_0x1B7ABE26CBCBF8C7) |
| `SET_PED_VOICE_FULL` / `_SET_PED_SCREAM` | AUDIO | client | [0x40CF0D12D142A9E8](https://docs.fivem.net/natives/?_0x40CF0D12D142A9E8) |
| `SET_PED_WALLA_DENSITY` | AUDIO | client | [0x149AEE66F0CB3A99](https://docs.fivem.net/natives/?_0x149AEE66F0CB3A99) |
| `SET_PLAYER_ANGRY` | AUDIO | client | [0xEA241BB04110F091](https://docs.fivem.net/natives/?_0xEA241BB04110F091) |
| `SET_POSITION_FOR_NULL_CONV_PED` | AUDIO | client | [0x33E3C6C6F2F0B506](https://docs.fivem.net/natives/?_0x33E3C6C6F2F0B506) |
| `SKIP_TO_NEXT_SCRIPTED_CONVERSATION_LINE` | AUDIO | client | [0x9663FE6B7A61EB00](https://docs.fivem.net/natives/?_0x9663FE6B7A61EB00) |
| `START_PRELOADED_CONVERSATION` | AUDIO | client | [0x23641AFE870AF385](https://docs.fivem.net/natives/?_0x23641AFE870AF385) |
| `START_SCRIPT_CONVERSATION` | AUDIO | client | [0x6B17C62C9635D2DC](https://docs.fivem.net/natives/?_0x6B17C62C9635D2DC) |
| `START_SCRIPT_PHONE_CONVERSATION` | AUDIO | client | [0x252E5F915EABB675](https://docs.fivem.net/natives/?_0x252E5F915EABB675) |
| `STOP_CURRENT_PLAYING_AMBIENT_SPEECH` | AUDIO | client | [0xB8BEC0CA6F0EDB0F](https://docs.fivem.net/natives/?_0xB8BEC0CA6F0EDB0F) |
| `STOP_CURRENT_PLAYING_SPEECH` / `_SET_PED_MUTE` | AUDIO | client | [0x7A73D05A607734C7](https://docs.fivem.net/natives/?_0x7A73D05A607734C7) |
| `STOP_PED_SPEAKING` | AUDIO | client | [0x9D64D7405520E3D3](https://docs.fivem.net/natives/?_0x9D64D7405520E3D3) |
| `STOP_PED_SPEAKING_SYNCED` | AUDIO | client | [0xAB6781A5F3101470](https://docs.fivem.net/natives/?_0xAB6781A5F3101470) |
| `STOP_SCRIPTED_CONVERSATION` | AUDIO | client | [0xD79DEEFB53455EBA](https://docs.fivem.net/natives/?_0xD79DEEFB53455EBA) |
| `UNBLOCK_SPEECH_CONTEXT_GROUP` | AUDIO | client | [0x2ACABED337622DF2](https://docs.fivem.net/natives/?_0x2ACABED337622DF2) |
| `_SET_PED_VOICE_GROUP` | AUDIO | client | [0x7CDC8C3B89F661B3](https://docs.fivem.net/natives/?_0x7CDC8C3B89F661B3) |
| `_SET_PED_VOICE_GROUP_RACE` | AUDIO | client | [0x0BABC1345ABBFB16](https://docs.fivem.net/natives/?_0x0BABC1345ABBFB16) |

## GTA network voice state

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `NETWORK_AM_I_MUTED_BY_GAMER` | NETWORK | client | [0xDF02A2C93F1F26DA](https://docs.fivem.net/natives/?_0xDF02A2C93F1F26DA) |
| `NETWORK_AM_I_MUTED_BY_PLAYER` | NETWORK | client | [0x9D6981DFC91A8604](https://docs.fivem.net/natives/?_0x9D6981DFC91A8604) |
| `NETWORK_APPLY_VOICE_PROXIMITY_OVERRIDE` / `IS_NETWORK_VEHICLE_BEEN_DAMAGED_BY_ANY_OBJECT` | NETWORK | client | [0xDBD2056652689917](https://docs.fivem.net/natives/?_0xDBD2056652689917) |
| `NETWORK_CLEAR_VOICE_CHANNEL` | NETWORK | client | [0xE036A705F989E049](https://docs.fivem.net/natives/?_0xE036A705F989E049) |
| `NETWORK_CLEAR_VOICE_PROXIMITY_OVERRIDE` | NETWORK | client | [0xF03755696450470C](https://docs.fivem.net/natives/?_0xF03755696450470C) |
| `NETWORK_GAMER_HAS_HEADSET` | NETWORK | client | [0xF2FD55CB574BCC55](https://docs.fivem.net/natives/?_0xF2FD55CB574BCC55) |
| `NETWORK_GET_TALKER_PROXIMITY` | NETWORK | client | [0x84F0F13120B4E098](https://docs.fivem.net/natives/?_0x84F0F13120B4E098) |
| `NETWORK_HAS_HEADSET` | NETWORK | client | [0xE870F9F1F7B4F1FA](https://docs.fivem.net/natives/?_0xE870F9F1F7B4F1FA) |
| `NETWORK_IS_GAMER_MUTED_BY_ME` | NETWORK | client | [0xCE60DE011B6C7978](https://docs.fivem.net/natives/?_0xCE60DE011B6C7978) |
| `NETWORK_IS_GAMER_TALKING` | NETWORK | client | [0x71C33B22606CD88A](https://docs.fivem.net/natives/?_0x71C33B22606CD88A) |
| `NETWORK_IS_LOCAL_TALKING` | NETWORK | client | [0xC0D2AF00BCC234CA](https://docs.fivem.net/natives/?_0xC0D2AF00BCC234CA) |
| `NETWORK_IS_PLAYER_MUTED_BY_ME` | NETWORK | client | [0x8C71288AE68EDE39](https://docs.fivem.net/natives/?_0x8C71288AE68EDE39) |
| `NETWORK_IS_PLAYER_TALKING` | NETWORK | client | [0x031E11F3D447647E](https://docs.fivem.net/natives/?_0x031E11F3D447647E) |
| `NETWORK_PLAYER_HAS_HEADSET` | NETWORK | client | [0x3FB99A8B08D18FD6](https://docs.fivem.net/natives/?_0x3FB99A8B08D18FD6) |
| `NETWORK_SESSION_IS_IN_VOICE_SESSION` | NETWORK | client | [0x855BC38818F6F684](https://docs.fivem.net/natives/?_0x855BC38818F6F684) |
| `NETWORK_SESSION_IS_VOICE_SESSION_BUSY` | NETWORK | client | [0xEF0912DDF7C4CB4B](https://docs.fivem.net/natives/?_0xEF0912DDF7C4CB4B) |
| `NETWORK_SESSION_VOICE_CONNECT_TO_PLAYER` / `_NETWORK_VOICE_CONNECT_TO_PLAYER` | NETWORK | client | [0xABD5E88B8A2D3DB2](https://docs.fivem.net/natives/?_0xABD5E88B8A2D3DB2) |
| `NETWORK_SESSION_VOICE_HOST` | NETWORK | client | [0x9C1556705F864230](https://docs.fivem.net/natives/?_0x9C1556705F864230) |
| `NETWORK_SESSION_VOICE_LEAVE` | NETWORK | client | [0x6793E42BE02B575D](https://docs.fivem.net/natives/?_0x6793E42BE02B575D) |
| `NETWORK_SESSION_VOICE_RESPOND_TO_REQUEST` / `NETWORK_SET_KEEP_FOCUSPOINT` | NETWORK | client | [0x7F8413B7FC2AA6B9](https://docs.fivem.net/natives/?_0x7F8413B7FC2AA6B9) |
| `NETWORK_SESSION_VOICE_SET_TIMEOUT` / `_0x5B8ED3DB018927B1` | NETWORK | client | [0x5B8ED3DB018927B1](https://docs.fivem.net/natives/?_0x5B8ED3DB018927B1) |
| `NETWORK_SET_TALKER_PROXIMITY` | NETWORK | client | [0xCBF12D65F95AD686](https://docs.fivem.net/natives/?_0xCBF12D65F95AD686) |
| `NETWORK_SET_VOICE_ACTIVE` | NETWORK | client | [0xBABEC9E69A91C57B](https://docs.fivem.net/natives/?_0xBABEC9E69A91C57B) |
| `NETWORK_SET_VOICE_CHANNEL` | NETWORK | client | [0xEF6212C2EFEF1A23](https://docs.fivem.net/natives/?_0xEF6212C2EFEF1A23) |

## Music events and beats

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `AUDIO_IS_SCRIPTED_MUSIC_PLAYING` | AUDIO | client | [0x845FFC3A4FEEFA3E](https://docs.fivem.net/natives/?_0x845FFC3A4FEEFA3E) |
| `BLOCK_DEATH_JINGLE` | AUDIO | client | [0xF154B8D1775B2DEC](https://docs.fivem.net/natives/?_0xF154B8D1775B2DEC) |
| `CANCEL_MUSIC_EVENT` | AUDIO | client | [0x5B17A90291133DA5](https://docs.fivem.net/natives/?_0x5B17A90291133DA5) |
| `FORCE_MUSIC_TRACK_LIST` / `_FORCE_RADIO_TRACK_LIST_POSITION` | AUDIO | client | [0x4E0AF9114608257C](https://docs.fivem.net/natives/?_0x4E0AF9114608257C) |
| `GET_AUDIBLE_MUSIC_TRACK_TEXT_ID` | AUDIO | client | [0x50B196FC9ED6545B](https://docs.fivem.net/natives/?_0x50B196FC9ED6545B) |
| `GET_CURRENT_TRACK_SOUND_NAME` / `_GET_CURRENT_RADIO_TRACK_NAME` | AUDIO | client | [0x34D66BC058019CE0](https://docs.fivem.net/natives/?_0x34D66BC058019CE0) |
| `GET_MUSIC_PLAYTIME` | AUDIO | client | [0xE7A0D23DC414507B](https://docs.fivem.net/natives/?_0xE7A0D23DC414507B) |
| `GET_MUSIC_VOL_SLIDER` | AUDIO | client | [0x3A48AB4445D499BE](https://docs.fivem.net/natives/?_0x3A48AB4445D499BE) |
| `GET_NEXT_AUDIBLE_BEAT` | AUDIO | client | [0xC64A06D939F826F5](https://docs.fivem.net/natives/?_0xC64A06D939F826F5) |
| `IS_GAME_IN_CONTROL_OF_MUSIC` | AUDIO | client | [0x6D28DC1671E334FD](https://docs.fivem.net/natives/?_0x6D28DC1671E334FD) |
| `IS_MUSIC_ONESHOT_PLAYING` | AUDIO | client | [0xA097AB275061FB21](https://docs.fivem.net/natives/?_0xA097AB275061FB21) |
| `PLAY_END_CREDITS_MUSIC` | AUDIO | client | [0xCD536C4D33DCC900](https://docs.fivem.net/natives/?_0xCD536C4D33DCC900) |
| `PREPARE_MUSIC_EVENT` | AUDIO | client | [0x1E5185B72EF5158A](https://docs.fivem.net/natives/?_0x1E5185B72EF5158A) |
| `TRIGGER_MUSIC_EVENT` | AUDIO | client | [0x706D57B0F50DA710](https://docs.fivem.net/natives/?_0x706D57B0F50DA710) |

## Other game audio

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `ACTIVATE_AUDIO_SLOWMO_MODE` | AUDIO | client | [0xD01005D2BA2EB778](https://docs.fivem.net/natives/?_0xD01005D2BA2EB778) |
| `ADD_ENTITY_TO_AUDIO_MIX_GROUP` / `_DYNAMIC_MIXER_RELATED_FN` | AUDIO | client | [0x153973AB99FE8980](https://docs.fivem.net/natives/?_0x153973AB99FE8980) |
| `CLEAR_ALL_BROKEN_GLASS` | AUDIO | client | [0xB32209EFFDC04913](https://docs.fivem.net/natives/?_0xB32209EFFDC04913) |
| `DEACTIVATE_AUDIO_SLOWMO_MODE` | AUDIO | client | [0xDDC635D5B3262C56](https://docs.fivem.net/natives/?_0xDDC635D5B3262C56) |
| `ENABLE_STUNT_JUMP_AUDIO` | AUDIO | client | [0xB81CF134AEB56FFB](https://docs.fivem.net/natives/?_0xB81CF134AEB56FFB) |
| `OVERRIDE_TREVOR_RAGE` | AUDIO | client | [0x13AD665062541A7E](https://docs.fivem.net/natives/?_0x13AD665062541A7E) |
| `RECORD_BROKEN_GLASS` | AUDIO | client | [0xFBE20329593DEC9D](https://docs.fivem.net/natives/?_0xFBE20329593DEC9D) |
| `RELEASE_WEAPON_AUDIO` | AUDIO | client | [0xCE4AC0439F607045](https://docs.fivem.net/natives/?_0xCE4AC0439F607045) |
| `REMOVE_ENTITY_FROM_AUDIO_MIX_GROUP` | AUDIO | client | [0x18EB48CFC41F2EA0](https://docs.fivem.net/natives/?_0x18EB48CFC41F2EA0) |
| `RESET_TREVOR_RAGE` | AUDIO | client | [0xE78503B10C4314E0](https://docs.fivem.net/natives/?_0xE78503B10C4314E0) |
| `SET_AUDIO_FLAG` | AUDIO | client | [0xB9EFD5C25018725A](https://docs.fivem.net/natives/?_0xB9EFD5C25018725A) |
| `SET_AUDIO_SPECIAL_EFFECT_MODE` | AUDIO | client | [0x12561FCBB62D5B9C](https://docs.fivem.net/natives/?_0x12561FCBB62D5B9C) |
| `SET_GPS_ACTIVE` | AUDIO | client | [0x3BD3F52BA9B1E4E8](https://docs.fivem.net/natives/?_0x3BD3F52BA9B1E4E8) |
| `SET_SCRIPT_UPDATE_DOOR_AUDIO` | AUDIO | client | [0x06C0023BED16DD6B](https://docs.fivem.net/natives/?_0x06C0023BED16DD6B) |
| `STOP_SMOKE_GRENADE_EXPLOSION_SOUNDS` | AUDIO | client | [0xE4E6DD5566D28C82](https://docs.fivem.net/natives/?_0xE4E6DD5566D28C82) |

## Peds, animals and movement

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `DISABLE_PED_PAIN_AUDIO` | AUDIO | client | [0xA9A41C1E940FB0E8](https://docs.fivem.net/natives/?_0xA9A41C1E940FB0E8) |
| `IS_ANIMAL_VOCALIZATION_PLAYING` | AUDIO | client | [0xC265DF9FB44A9FBD](https://docs.fivem.net/natives/?_0xC265DF9FB44A9FBD) |
| `IS_PED_RINGTONE_PLAYING` | AUDIO | client | [0x1E8E5E20937E3137](https://docs.fivem.net/natives/?_0x1E8E5E20937E3137) |
| `OVERRIDE_PLAYER_GROUND_MATERIAL` | AUDIO | client | [0xD2CC78CD3D0B50F9](https://docs.fivem.net/natives/?_0xD2CC78CD3D0B50F9) |
| `PLAY_ANIMAL_VOCALIZATION` | AUDIO | client | [0xEE066C7006C49C0A](https://docs.fivem.net/natives/?_0xEE066C7006C49C0A) |
| `PLAY_PAIN` | AUDIO | client | [0xBC9AE166038A5CEC](https://docs.fivem.net/natives/?_0xBC9AE166038A5CEC) |
| `PLAY_PED_RINGTONE` | AUDIO | client | [0xF9E56683CA8E11A5](https://docs.fivem.net/natives/?_0xF9E56683CA8E11A5) |
| `RESET_PED_AUDIO_FLAGS` | AUDIO | client | [0xF54BB7B61036F335](https://docs.fivem.net/natives/?_0xF54BB7B61036F335) |
| `SET_ANIMAL_MOOD` | AUDIO | client | [0xCC97B29285B1DC3B](https://docs.fivem.net/natives/?_0xCC97B29285B1DC3B) |
| `SET_PED_CLOTH_EVENTS_ENABLED` / `_SET_PED_AUDIO_FOOTSTEP_QUIET` | AUDIO | client | [0x29DA3CA8D8B2692D](https://docs.fivem.net/natives/?_0x29DA3CA8D8B2692D) |
| `STOP_PED_RINGTONE` | AUDIO | client | [0x6C5AE23EFA885092](https://docs.fivem.net/natives/?_0x6C5AE23EFA885092) |
| `USE_FOOTSTEP_SCRIPT_SWEETENERS` | AUDIO | client | [0xBF4DC1784BE94DFA](https://docs.fivem.net/natives/?_0xBF4DC1784BE94DFA) |
| `_SET_PED_AUDIO_FOOTSTEP_LOUD` | AUDIO | client | [0x0653B735BFBDFE87](https://docs.fivem.net/natives/?_0x0653B735BFBDFE87) |
| `_SET_PED_AUDIO_GENDER` | AUDIO | client | [0xA5342D390CDA41D6](https://docs.fivem.net/natives/?_0xA5342D390CDA41D6) |

## Radio and stations

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `CAN_VEHICLE_RECEIVE_CB_RADIO` / `_IS_VEHICLE_RADIO_LOUD` | AUDIO | client | [0x032A116663A4D5AC](https://docs.fivem.net/natives/?_0x032A116663A4D5AC) |
| `CLEAR_CUSTOM_RADIO_TRACK_LIST` | AUDIO | client | [0x1654F24A88A8E3FE](https://docs.fivem.net/natives/?_0x1654F24A88A8E3FE) |
| `DOES_PLAYER_VEH_HAVE_RADIO` | AUDIO | client | [0x109697E2FFBAC8A1](https://docs.fivem.net/natives/?_0x109697E2FFBAC8A1) |
| `FIND_RADIO_STATION_INDEX` | AUDIO | client | [0x8D67489793FF428B](https://docs.fivem.net/natives/?_0x8D67489793FF428B) |
| `FREEZE_RADIO_STATION` | AUDIO | client | [0x344F393B027E38C3](https://docs.fivem.net/natives/?_0x344F393B027E38C3) |
| `GET_NUM_UNLOCKED_RADIO_STATIONS` / `_MAX_RADIO_STATION_INDEX` | AUDIO | client | [0xF1620ECB50E01DE7](https://docs.fivem.net/natives/?_0xF1620ECB50E01DE7) |
| `GET_PLAYER_RADIO_STATION_GENRE` | AUDIO | client | [0xA571991A7FE6CCEB](https://docs.fivem.net/natives/?_0xA571991A7FE6CCEB) |
| `GET_PLAYER_RADIO_STATION_INDEX` | AUDIO | client | [0xE8AF77C4C06ADC93](https://docs.fivem.net/natives/?_0xE8AF77C4C06ADC93) |
| `GET_PLAYER_RADIO_STATION_NAME` | AUDIO | client | [0xF6D733C32076AD03](https://docs.fivem.net/natives/?_0xF6D733C32076AD03) |
| `GET_RADIO_STATION_NAME` | AUDIO | client | [0xB28ECA15046CA8B9](https://docs.fivem.net/natives/?_0xB28ECA15046CA8B9) |
| `IS_MOBILE_PHONE_RADIO_ACTIVE` | AUDIO | client | [0xB35CE999E8EF317E](https://docs.fivem.net/natives/?_0xB35CE999E8EF317E) |
| `IS_PLAYER_VEH_RADIO_ENABLE` / `_IS_PLAYER_VEHICLE_RADIO_ENABLED` | AUDIO | client | [0x5F43D83FD6738741](https://docs.fivem.net/natives/?_0x5F43D83FD6738741) |
| `IS_RADIO_FADED_OUT` | AUDIO | client | [0x0626A247D2405330](https://docs.fivem.net/natives/?_0x0626A247D2405330) |
| `IS_RADIO_RETUNING` | AUDIO | client | [0xA151A7394A214E65](https://docs.fivem.net/natives/?_0xA151A7394A214E65) |
| `IS_RADIO_STATION_FAVOURITED` / `_IS_RADIO_STATION_VISIBLE` | AUDIO | client | [0x2B1784DB08AFEA79](https://docs.fivem.net/natives/?_0x2B1784DB08AFEA79) |
| `IS_VEHICLE_RADIO_ON` / `_IS_VEHICLE_RADIO_ENABLED` | AUDIO | client | [0x0BE4BE946463F917](https://docs.fivem.net/natives/?_0x0BE4BE946463F917) |
| `LOCK_RADIO_STATION` / `_SET_RADIO_STATION_DISABLED` / `_LOCK_RADIO_STATION` | AUDIO | client | [0x477D9DB48F889591](https://docs.fivem.net/natives/?_0x477D9DB48F889591) |
| `LOCK_RADIO_STATION_TRACK_LIST` | AUDIO | client | [0xFF5E5EA2DCEEACF3](https://docs.fivem.net/natives/?_0xFF5E5EA2DCEEACF3) |
| `SET_CUSTOM_RADIO_TRACK_LIST` | AUDIO | client | [0x4E404A9361F75BB2](https://docs.fivem.net/natives/?_0x4E404A9361F75BB2) |
| `SET_EMITTER_RADIO_STATION` | AUDIO | client | [0xACF57305B12AF907](https://docs.fivem.net/natives/?_0xACF57305B12AF907) |
| `SET_FRONTEND_RADIO_ACTIVE` | AUDIO | client | [0xF7F26C6E9CC9EBB8](https://docs.fivem.net/natives/?_0xF7F26C6E9CC9EBB8) |
| `SET_GLOBAL_RADIO_SIGNAL_LEVEL` | AUDIO | client | [0x159B7318403A1CD8](https://docs.fivem.net/natives/?_0x159B7318403A1CD8) |
| `SET_INITIAL_PLAYER_STATION` | AUDIO | client | [0x88795F13FACDA88D](https://docs.fivem.net/natives/?_0x88795F13FACDA88D) |
| `SET_MOBILE_PHONE_RADIO_STATE` | AUDIO | client | [0xBF286C554784F3DF](https://docs.fivem.net/natives/?_0xBF286C554784F3DF) |
| `SET_MOBILE_RADIO_ENABLED_DURING_GAMEPLAY` | AUDIO | client | [0x1098355A16064BB3](https://docs.fivem.net/natives/?_0x1098355A16064BB3) |
| `SET_POSITIONED_PLAYER_VEHICLE_RADIO_EMITTER_ENABLED` | AUDIO | client | [0xDA07819E452FFE8F](https://docs.fivem.net/natives/?_0xDA07819E452FFE8F) |
| `SET_RADIO_AUTO_UNFREEZE` | AUDIO | client | [0xC1AA9F53CE982990](https://docs.fivem.net/natives/?_0xC1AA9F53CE982990) |
| `SET_RADIO_FRONTEND_FADE_TIME` | AUDIO | client | [0x2C96CDB04FCA358E](https://docs.fivem.net/natives/?_0x2C96CDB04FCA358E) |
| `SET_RADIO_STATION_MUSIC_ONLY` | AUDIO | client | [0x774BD811F656A122](https://docs.fivem.net/natives/?_0x774BD811F656A122) |
| `SET_RADIO_TO_STATION_INDEX` | AUDIO | client | [0xA619B168B8A8570F](https://docs.fivem.net/natives/?_0xA619B168B8A8570F) |
| `SET_RADIO_TO_STATION_NAME` | AUDIO | client | [0xC69EDA28699D5107](https://docs.fivem.net/natives/?_0xC69EDA28699D5107) |
| `SET_RADIO_TRACK` | AUDIO | client | [0xB39786F201FEE30B](https://docs.fivem.net/natives/?_0xB39786F201FEE30B) |
| `SET_USER_RADIO_CONTROL_ENABLED` | AUDIO | client | [0x19F21E63AE6EAE4E](https://docs.fivem.net/natives/?_0x19F21E63AE6EAE4E) |
| `SET_VEHICLE_RADIO_ENABLED` | AUDIO | client | [0x3B988190C0AA6C0B](https://docs.fivem.net/natives/?_0x3B988190C0AA6C0B) |
| `SET_VEHICLE_RADIO_LOUD` | AUDIO | client | [0xBB6F1CAEC68B0BCE](https://docs.fivem.net/natives/?_0xBB6F1CAEC68B0BCE) |
| `SET_VEH_RADIO_STATION` | AUDIO | client | [0x1B9C0099CB942AC6](https://docs.fivem.net/natives/?_0x1B9C0099CB942AC6) |
| `SKIP_RADIO_FORWARD` | AUDIO | client | [0x6DDBBDD98E2E9C25](https://docs.fivem.net/natives/?_0x6DDBBDD98E2E9C25) |
| `UNFREEZE_RADIO_STATION` | AUDIO | client | [0xFC00454CF60B91DD](https://docs.fivem.net/natives/?_0xFC00454CF60B91DD) |
| `UNLOCK_RADIO_STATION_TRACK_LIST` | AUDIO | client | [0x031ACB6ABA18C729](https://docs.fivem.net/natives/?_0x031ACB6ABA18C729) |
| `UPDATE_UNLOCKABLE_DJ_RADIO_TRACKS` / `_UPDATE_LSUR` | AUDIO | client | [0x47AED84213A47510](https://docs.fivem.net/natives/?_0x47AED84213A47510) |
| `_GET_CURRENT_RADIO_TRACK_PLAYBACK_TIME` / `_GET_CURRENT_RADIO_STATION_HASH` | AUDIO | client | [0x3E65CDE5215832C1](https://docs.fivem.net/natives/?_0x3E65CDE5215832C1) |
| `_SET_RADIO_STATION_IS_VISIBLE` | AUDIO | client | [0x4CAFEBFA21EC188D](https://docs.fivem.net/natives/?_0x4CAFEBFA21EC188D) |
| `_SET_RADIO_TRACK_MIX` | AUDIO | client | [0x2CB0075110BE1E56](https://docs.fivem.net/natives/?_0x2CB0075110BE1E56) |
| `_SET_VEH_HAS_RADIO_OVERRIDE` | AUDIO | client | [0x3E45765F3FBB582F](https://docs.fivem.net/natives/?_0x3E45765F3FBB582F) |

## Related GTA calls

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `ATTACH_TV_AUDIO_TO_ENTITY` | GRAPHICS | client | [0x845BAD77CC770633](https://docs.fivem.net/natives/?_0x845BAD77CC770633) |
| `GET_FILENAME_FOR_AUDIO_CONVERSATION` / `_GET_LABEL_TEXT` | HUD | client | [0x7B5280EBA9840C72](https://docs.fivem.net/natives/?_0x7B5280EBA9840C72) |
| `GET_INTERIOR_FROM_ENTITY` | INTERIOR | client | [0x2107BA504071A6BB](https://docs.fivem.net/natives/?_0x2107BA504071A6BB) |
| `GET_ROOM_KEY_FROM_ENTITY` | INTERIOR | client | [0x47C2A06D4F5F424B](https://docs.fivem.net/natives/?_0x47C2A06D4F5F424B) |
| `IS_PLAYER_PRESSING_HORN` | PLAYER | client | [0xFA1E2BF8B10598F9](https://docs.fivem.net/natives/?_0xFA1E2BF8B10598F9) |
| `IS_VEHICLE_ALARM_ACTIVATED` | VEHICLE | client | [0x4319E335B71FFF34](https://docs.fivem.net/natives/?_0x4319E335B71FFF34) |
| `IS_VEHICLE_SIREN_AUDIO_ON` / `_IS_VEHICLE_SIREN_SOUND_ON` | VEHICLE | client | [0xB5CC40FBCB586380](https://docs.fivem.net/natives/?_0xB5CC40FBCB586380) |
| `IS_VEHICLE_SIREN_ON` | VEHICLE | client | [0x4C9BF537BE2634B2](https://docs.fivem.net/natives/?_0x4C9BF537BE2634B2) |
| `REGISTER_SYNCHRONISED_SCRIPT_SPEECH` | CUTSCENE | client | [0x2131046957F31B04](https://docs.fivem.net/natives/?_0x2131046957F31B04) |
| `SET_FORCE_FOOTSTEP_UPDATE` | PED | client | [0x129466ED55140F8D](https://docs.fivem.net/natives/?_0x129466ED55140F8D) |
| `SET_TV_AUDIO_FRONTEND` | GRAPHICS | client | [0x113D2C5DC57E1774](https://docs.fivem.net/natives/?_0x113D2C5DC57E1774) |
| `SET_VEHICLE_ALARM` | VEHICLE | client | [0xCDE5E70C1DDB954C](https://docs.fivem.net/natives/?_0xCDE5E70C1DDB954C) |
| `SET_VEHICLE_ENGINE_ON` | VEHICLE | client | [0x2497C4717C8B881E](https://docs.fivem.net/natives/?_0x2497C4717C8B881E) |
| `SET_VEHICLE_HAS_MUTED_SIRENS` / `DISABLE_VEHICLE_IMPACT_EXPLOSION_ACTIVATION` / `_SET_DISABLE_VEHICLE_SIREN_SOUND` | VEHICLE | client | [0xD8050E0EB60CF274](https://docs.fivem.net/natives/?_0xD8050E0EB60CF274) |
| `SET_VEHICLE_SIREN` | VEHICLE | client | [0xF4924635A19EB37D](https://docs.fivem.net/natives/?_0xF4924635A19EB37D) |
| `START_VEHICLE_ALARM` | VEHICLE | client | [0xB8FF7AB45305C345](https://docs.fivem.net/natives/?_0xB8FF7AB45305C345) |
| `START_VEHICLE_HORN` | VEHICLE | client | [0x9C8C6504B5B63D2C](https://docs.fivem.net/natives/?_0x9C8C6504B5B63D2C) |

## Scenes and emitters

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `CLEAR_AMBIENT_ZONE_LIST_STATE` | AUDIO | client | [0x120C48C614909FA4](https://docs.fivem.net/natives/?_0x120C48C614909FA4) |
| `CLEAR_AMBIENT_ZONE_STATE` | AUDIO | client | [0x218DD44AAAC964FF](https://docs.fivem.net/natives/?_0x218DD44AAAC964FF) |
| `IS_AMBIENT_ZONE_ENABLED` | AUDIO | client | [0x01E2817A479A7F9B](https://docs.fivem.net/natives/?_0x01E2817A479A7F9B) |
| `IS_AUDIO_SCENE_ACTIVE` | AUDIO | client | [0xB65B60556E2A9225](https://docs.fivem.net/natives/?_0xB65B60556E2A9225) |
| `LINK_STATIC_EMITTER_TO_ENTITY` / `_LINK_STATIC_EMITTER_TO_ENTITY` | AUDIO | client | [0x651D3228960D08AF](https://docs.fivem.net/natives/?_0x651D3228960D08AF) |
| `REFRESH_CLOSEST_OCEAN_SHORELINE` | AUDIO | client | [0x5D2BFAAB8D956E0E](https://docs.fivem.net/natives/?_0x5D2BFAAB8D956E0E) |
| `REMOVE_PORTAL_SETTINGS_OVERRIDE` | AUDIO | client | [0xB4BBFD9CD8B3922B](https://docs.fivem.net/natives/?_0xB4BBFD9CD8B3922B) |
| `SCRIPT_OVERRIDES_WIND_ELEVATION` | AUDIO | client | [0x70B8EC8FC108A634](https://docs.fivem.net/natives/?_0x70B8EC8FC108A634) |
| `SET_AMBIENT_ZONE_LIST_STATE` | AUDIO | client | [0x9748FA4DE50CCE3E](https://docs.fivem.net/natives/?_0x9748FA4DE50CCE3E) |
| `SET_AMBIENT_ZONE_LIST_STATE_PERSISTENT` | AUDIO | client | [0xF3638DAE8C4045E1](https://docs.fivem.net/natives/?_0xF3638DAE8C4045E1) |
| `SET_AMBIENT_ZONE_STATE` | AUDIO | client | [0xBDA07E5950085E46](https://docs.fivem.net/natives/?_0xBDA07E5950085E46) |
| `SET_AMBIENT_ZONE_STATE_PERSISTENT` | AUDIO | client | [0x1D6650420CEC9D3B](https://docs.fivem.net/natives/?_0x1D6650420CEC9D3B) |
| `SET_AUDIO_SCENE_VARIABLE` | AUDIO | client | [0xEF21A9EF089A2668](https://docs.fivem.net/natives/?_0xEF21A9EF089A2668) |
| `SET_PORTAL_SETTINGS_OVERRIDE` | AUDIO | client | [0x044DBAD7A7FA2BE5](https://docs.fivem.net/natives/?_0x044DBAD7A7FA2BE5) |
| `SET_STATIC_EMITTER_ENABLED` | AUDIO | client | [0x399D2D3B33F1B8EB](https://docs.fivem.net/natives/?_0x399D2D3B33F1B8EB) |
| `START_AUDIO_SCENE` | AUDIO | client | [0x013A80FC08F6E4F2](https://docs.fivem.net/natives/?_0x013A80FC08F6E4F2) |
| `STOP_AUDIO_SCENE` | AUDIO | client | [0xDFE8422B3B94E688](https://docs.fivem.net/natives/?_0xDFE8422B3B94E688) |
| `STOP_AUDIO_SCENES` | AUDIO | client | [0xBAC7FC81A75EC1A1](https://docs.fivem.net/natives/?_0xBAC7FC81A75EC1A1) |

## Scripted sounds and IDs

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `GET_NETWORK_ID_FROM_SOUND_ID` | AUDIO | client | [0x2DE3F0A134FFBC0D](https://docs.fivem.net/natives/?_0x2DE3F0A134FFBC0D) |
| `GET_SOUND_ID` | AUDIO | client | [0x430386FE9BF80B45](https://docs.fivem.net/natives/?_0x430386FE9BF80B45) |
| `GET_SOUND_ID_FROM_NETWORK_ID` | AUDIO | client | [0x75262FD12D0A1C84](https://docs.fivem.net/natives/?_0x75262FD12D0A1C84) |
| `HAS_SOUND_FINISHED` | AUDIO | client | [0xFCBDCE714A7C88E5](https://docs.fivem.net/natives/?_0xFCBDCE714A7C88E5) |
| `PLAY_DEFERRED_SOUND_FRONTEND` | AUDIO | client | [0xCADA5A0D0702381E](https://docs.fivem.net/natives/?_0xCADA5A0D0702381E) |
| `PLAY_SOUND` | AUDIO | client | [0x7FF4944CC209192D](https://docs.fivem.net/natives/?_0x7FF4944CC209192D) |
| `PLAY_SOUND_FROM_COORD` | AUDIO | client | [0x8D8686B622B88120](https://docs.fivem.net/natives/?_0x8D8686B622B88120) |
| `PLAY_SOUND_FROM_ENTITY` | AUDIO | client | [0xE65F427EB70AB1ED](https://docs.fivem.net/natives/?_0xE65F427EB70AB1ED) |
| `PLAY_SOUND_FRONTEND` | AUDIO | client | [0x67C540AA08E4A6F5](https://docs.fivem.net/natives/?_0x67C540AA08E4A6F5) |
| `RELEASE_SOUND_ID` | AUDIO | client | [0x353FC880830B88FA](https://docs.fivem.net/natives/?_0x353FC880830B88FA) |
| `SET_VARIABLE_ON_SOUND` | AUDIO | client | [0xAD6B3148A78AE9B6](https://docs.fivem.net/natives/?_0xAD6B3148A78AE9B6) |
| `STOP_SOUND` | AUDIO | client | [0xA3B0C41BA5CC0BB5](https://docs.fivem.net/natives/?_0xA3B0C41BA5CC0BB5) |
| `UPDATE_SOUND_COORD` | AUDIO | client | [0x7EC3C679D0E7E46B](https://docs.fivem.net/natives/?_0x7EC3C679D0E7E46B) |

## Streams

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `GET_STREAM_PLAY_TIME` | AUDIO | client | [0x4E72BBDBCA58A3DB](https://docs.fivem.net/natives/?_0x4E72BBDBCA58A3DB) |
| `IS_STREAM_PLAYING` | AUDIO | client | [0xD11FA52EB849D978](https://docs.fivem.net/natives/?_0xD11FA52EB849D978) |
| `LOAD_STREAM` | AUDIO | client | [0x1F1F957154EC51DF](https://docs.fivem.net/natives/?_0x1F1F957154EC51DF) |
| `LOAD_STREAM_WITH_START_OFFSET` | AUDIO | client | [0x59C16B79F53B3712](https://docs.fivem.net/natives/?_0x59C16B79F53B3712) |
| `OVERRIDE_UNDERWATER_STREAM` | AUDIO | client | [0xF2A9CDABCEA04BD6](https://docs.fivem.net/natives/?_0xF2A9CDABCEA04BD6) |
| `PLAY_STREAM_FROM_OBJECT` | AUDIO | client | [0xEBAA9B64D76356FD](https://docs.fivem.net/natives/?_0xEBAA9B64D76356FD) |
| `PLAY_STREAM_FROM_PED` | AUDIO | client | [0x89049DD63C08B5D1](https://docs.fivem.net/natives/?_0x89049DD63C08B5D1) |
| `PLAY_STREAM_FROM_POSITION` / `SPECIAL_FRONTEND_EQUAL` | AUDIO | client | [0x21442F412E8DE56B](https://docs.fivem.net/natives/?_0x21442F412E8DE56B) |
| `PLAY_STREAM_FROM_VEHICLE` | AUDIO | client | [0xB70374A758007DFA](https://docs.fivem.net/natives/?_0xB70374A758007DFA) |
| `PLAY_STREAM_FRONTEND` | AUDIO | client | [0x58FCE43488F9F5F4](https://docs.fivem.net/natives/?_0x58FCE43488F9F5F4) |
| `SET_VARIABLE_ON_STREAM` | AUDIO | client | [0x2F9D3834AEB9EF79](https://docs.fivem.net/natives/?_0x2F9D3834AEB9EF79) |
| `SET_VARIABLE_ON_UNDER_WATER_STREAM` | AUDIO | client | [0x733ADF241531E5C2](https://docs.fivem.net/natives/?_0x733ADF241531E5C2) |
| `STOP_STREAM` | AUDIO | client | [0xA4718A1419D18151](https://docs.fivem.net/natives/?_0xA4718A1419D18151) |

## Unnamed hashes

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| Unnamed | AUDIO | client | [0x02E93C796ABD3A97](https://docs.fivem.net/natives/?_0x02E93C796ABD3A97) |
| Unnamed | AUDIO | client | [0x11579D940949C49E](https://docs.fivem.net/natives/?_0x11579D940949C49E) |
| Unnamed | AUDIO | client | [0x19AF7ED9B9D23058](https://docs.fivem.net/natives/?_0x19AF7ED9B9D23058) |
| Unnamed | AUDIO | client | [0x2DD39BF3E2F9C47F](https://docs.fivem.net/natives/?_0x2DD39BF3E2F9C47F) |
| Unnamed | AUDIO | client | [0x43FA0DFC5DF87815](https://docs.fivem.net/natives/?_0x43FA0DFC5DF87815) |
| Unnamed | AUDIO | client | [0x55ECF4D13D9903B0](https://docs.fivem.net/natives/?_0x55ECF4D13D9903B0) |
| Unnamed | AUDIO | client | [0x58BB377BEC7CD5F4](https://docs.fivem.net/natives/?_0x58BB377BEC7CD5F4) |
| Unnamed | AUDIO | client | [0x5B9853296731E88D](https://docs.fivem.net/natives/?_0x5B9853296731E88D) |
| Unnamed | AUDIO | client | [0x8BF907833BE275DE](https://docs.fivem.net/natives/?_0x8BF907833BE275DE) |
| Unnamed | AUDIO | client | [0x97FFB4ADEED08066](https://docs.fivem.net/natives/?_0x97FFB4ADEED08066) |
| Unnamed | AUDIO | client | [0x9AC92EED5E4793AB](https://docs.fivem.net/natives/?_0x9AC92EED5E4793AB) |
| Unnamed | AUDIO | client | [0x9BD7BD55E4533183](https://docs.fivem.net/natives/?_0x9BD7BD55E4533183) |
| Unnamed | AUDIO | client | [0x9D3AF56E94C9AE98](https://docs.fivem.net/natives/?_0x9D3AF56E94C9AE98) |
| Unnamed | AUDIO | client | [0xB542DE8C3D1CB210](https://docs.fivem.net/natives/?_0xB542DE8C3D1CB210) |
| Unnamed | AUDIO | client | [0xBEF34B1D9624D5DD](https://docs.fivem.net/natives/?_0xBEF34B1D9624D5DD) |
| Unnamed | AUDIO | client | [0xC1805D05E6D4FE10](https://docs.fivem.net/natives/?_0xC1805D05E6D4FE10) |
| Unnamed | AUDIO | client | [0xDD6BCF9E94425DF9](https://docs.fivem.net/natives/?_0xDD6BCF9E94425DF9) |
| Unnamed | AUDIO | client | [0xF3365489E0DD50F9](https://docs.fivem.net/natives/?_0xF3365489E0DD50F9) |
| Unnamed | AUDIO | client | [0xFF266D1D0EB1195D](https://docs.fivem.net/natives/?_0xFF266D1D0EB1195D) |

## Vehicles and sirens

| Name and aliases | Namespace | Side | Reference |
| --- | --- | --- | --- |
| `BLIP_SIREN` | AUDIO | client | [0x1B9025BDA76822B6](https://docs.fivem.net/natives/?_0x1B9025BDA76822B6) |
| `DISTANT_COP_CAR_SIRENS` / `_FORCE_AMBIENT_SIREN` | AUDIO | client | [0x552369F549563AD5](https://docs.fivem.net/natives/?_0x552369F549563AD5) |
| `ENABLE_STALL_WARNING_SOUNDS` | AUDIO | client | [0xC15907D667F7CFB2](https://docs.fivem.net/natives/?_0xC15907D667F7CFB2) |
| `ENABLE_VEHICLE_EXHAUST_POPS` | AUDIO | client | [0x2BE4BC731D039D5A](https://docs.fivem.net/natives/?_0x2BE4BC731D039D5A) |
| `ENABLE_VEHICLE_FANBELT_DAMAGE` | AUDIO | client | [0x1C073274E065C6D2](https://docs.fivem.net/natives/?_0x1C073274E065C6D2) |
| `FORCE_USE_AUDIO_GAME_OBJECT` / `_SET_VEHICLE_AUDIO` / `_FORCE_VEHICLE_ENGINE_AUDIO` | AUDIO | client | [0x4F0C413926060B38](https://docs.fivem.net/natives/?_0x4F0C413926060B38) |
| `GET_VEHICLE_DEFAULT_HORN` | AUDIO | client | [0x02165D55000219AC](https://docs.fivem.net/natives/?_0x02165D55000219AC) |
| `GET_VEHICLE_DEFAULT_HORN_IGNORE_MODS` / `_GET_VEHICLE_HORN_HASH` | AUDIO | client | [0xACB5DCCA1EC76840](https://docs.fivem.net/natives/?_0xACB5DCCA1EC76840) |
| `GET_VEHICLE_HORN_SOUND_INDEX` / `_GET_VEHICLE_DEFAULT_HORN_VARIATION` | AUDIO | client | [0xD53F3A29BCE2580E](https://docs.fivem.net/natives/?_0xD53F3A29BCE2580E) |
| `IS_HORN_ACTIVE` | AUDIO | client | [0x9D6BFC12B05C6121](https://docs.fivem.net/natives/?_0x9D6BFC12B05C6121) |
| `IS_VEHICLE_AUDIBLY_DAMAGED` | AUDIO | client | [0x5DB8010EE71FDEF2](https://docs.fivem.net/natives/?_0x5DB8010EE71FDEF2) |
| `OVERRIDE_VEH_HORN` | AUDIO | client | [0x3CDC1E622CCE0356](https://docs.fivem.net/natives/?_0x3CDC1E622CCE0356) |
| `PLAY_VEHICLE_DOOR_CLOSE_SOUND` | AUDIO | client | [0x62A456AA4769EF34](https://docs.fivem.net/natives/?_0x62A456AA4769EF34) |
| `PLAY_VEHICLE_DOOR_OPEN_SOUND` | AUDIO | client | [0x3A539D52857EA82D](https://docs.fivem.net/natives/?_0x3A539D52857EA82D) |
| `RESET_VEHICLE_STARTUP_REV_SOUND` | AUDIO | client | [0xD2DCCD8E16E20997](https://docs.fivem.net/natives/?_0xD2DCCD8E16E20997) |
| `SET_AGGRESSIVE_HORNS` | AUDIO | client | [0x395BF71085D1B1D9](https://docs.fivem.net/natives/?_0x395BF71085D1B1D9) |
| `SET_AUDIO_VEHICLE_PRIORITY` | AUDIO | client | [0xE5564483E407F914](https://docs.fivem.net/natives/?_0xE5564483E407F914) |
| `SET_HORN_ENABLED` | AUDIO | client | [0x76D683C108594D0E](https://docs.fivem.net/natives/?_0x76D683C108594D0E) |
| `SET_SIREN_WITH_NO_DRIVER` | AUDIO | client | [0x1FEF0683B96EBCF2](https://docs.fivem.net/natives/?_0x1FEF0683B96EBCF2) |
| `SET_VEHICLE_AUDIO_BODY_DAMAGE_FACTOR` | AUDIO | client | [0x01BB4D577D38BD9E](https://docs.fivem.net/natives/?_0x01BB4D577D38BD9E) |
| `SET_VEHICLE_AUDIO_ENGINE_DAMAGE_FACTOR` | AUDIO | client | [0x59E7B488451F4D3A](https://docs.fivem.net/natives/?_0x59E7B488451F4D3A) |
| `SET_VEHICLE_BOOST_ACTIVE` | AUDIO | client | [0x4A04DE7CAB2739A1](https://docs.fivem.net/natives/?_0x4A04DE7CAB2739A1) |
| `SET_VEHICLE_STARTUP_REV_SOUND` | AUDIO | client | [0xF1F8157B8C3F171C](https://docs.fivem.net/natives/?_0xF1F8157B8C3F171C) |
| `USE_SIREN_AS_HORN` | AUDIO | client | [0xFA932DE350266EF8](https://docs.fivem.net/natives/?_0xFA932DE350266EF8) |
| `_FORCE_VEHICLE_ENGINE_SYNTH` | AUDIO | client | [0xEB7D0E1FCC8FE17A](https://docs.fivem.net/natives/?_0xEB7D0E1FCC8FE17A) |
| `_SET_SIREN_KEEP_ON` | AUDIO | client | [0xF584CF8529B51434](https://docs.fivem.net/natives/?_0xF584CF8529B51434) |
| `_SET_VEHICLE_HORN_VARIATION` | AUDIO | client | [0x0350E7E17BA767D0](https://docs.fivem.net/natives/?_0x0350E7E17BA767D0) |
| `_SOUND_VEHICLE_HORN_THIS_FRAME` | AUDIO | client | [0x9C11908013EA4715](https://docs.fivem.net/natives/?_0x9C11908013EA4715) |
| `_TRIGGER_SIREN` | AUDIO | client | [0x66C3FB05206041BA](https://docs.fivem.net/natives/?_0x66C3FB05206041BA) |
