/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사 마법과 기사단장 검격 이펙트의 그림 표 (12-26) — tools/art-src/another/magic/spells.py가 만드는 파일이니 직접 고치지 말 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

//파일 이름, 칸 크기, 장 수, 한 줄의 장 수, 한 장의 시간, 빛 섞기, 붙잡는 점, 방향 줄 수(1 = 방향 없음), 휘두르는 쪽이 따로인지
public enum FxSheet {

	CIRCLE_ARCANE( "magic/circle_arcane", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_ARCANE( "magic/hand_arcane", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_FIRE( "magic/circle_fire", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_FIRE( "magic/hand_fire", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_ICE( "magic/circle_ice", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_ICE( "magic/hand_ice", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_STORM( "magic/circle_storm", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_STORM( "magic/hand_storm", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_EARTH( "magic/circle_earth", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_EARTH( "magic/hand_earth", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_STEEL( "magic/circle_steel", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_STEEL( "magic/hand_steel", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_WIND( "magic/circle_wind", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_WIND( "magic/hand_wind", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_STAR( "magic/circle_star", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_STAR( "magic/hand_star", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_ECLIPSE( "magic/circle_eclipse", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_ECLIPSE( "magic/hand_eclipse", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLE_WATER( "magic/circle_water", 52, 52, 18, 18, 0.034f, 0.8f, 26.0f, 26.0f, 1, false ),
	HAND_WATER( "magic/hand_water", 36, 36, 11, 11, 0.032f, 1.0f, 18.0f, 18.0f, 17, false ),
	CIRCLEL_FIRE( "magic/circlel_fire", 88, 88, 20, 20, 0.036f, 0.8f, 44.0f, 44.0f, 1, false ),
	CIRCLEL_ICE( "magic/circlel_ice", 88, 88, 20, 20, 0.036f, 0.8f, 44.0f, 44.0f, 1, false ),
	CIRCLEL_STEEL( "magic/circlel_steel", 88, 88, 20, 20, 0.036f, 0.8f, 44.0f, 44.0f, 1, false ),
	A_MARK( "magic/a_mark", 20, 20, 12, 12, 0.07f, 1.0f, 10.0f, 10.0f, 1, false ),
	A_BOLT( "magic/a_bolt", 30, 30, 6, 6, 0.04f, 1.0f, 15.0f, 15.0f, 17, false ),
	A_HIT( "magic/a_hit", 40, 40, 11, 11, 0.034f, 1.0f, 20.0f, 20.0f, 1, false ),
	A_SLASH( "magic/a_slash", 72, 72, 11, 11, 0.032f, 1.0f, 36.0f, 36.0f, 17, false ),
	A_ARMOR( "magic/a_armor", 44, 48, 16, 16, 0.036f, 1.0f, 22.0f, 24.0f, 1, false ),
	A_BLINK( "magic/a_blink", 40, 56, 12, 12, 0.03f, 1.0f, 20.0f, 40.0f, 1, false ),
	A_WAKE( "magic/a_wake", 56, 56, 13, 13, 0.034f, 0.8f, 28.0f, 28.0f, 1, false ),
	F_BOLT( "magic/f_bolt", 34, 34, 6, 6, 0.04f, 1.0f, 17.0f, 17.0f, 17, false ),
	F_BURST( "magic/f_burst", 64, 64, 14, 14, 0.035f, 0.8f, 32.0f, 32.0f, 1, false ),
	F_BREATH( "magic/f_breath", 116, 116, 14, 14, 0.034f, 0.8f, 40.0f, 40.0f, 17, false ),
	F_BREATHS( "magic/f_breaths", 72, 72, 14, 14, 0.034f, 0.8f, 26.0f, 26.0f, 17, false ),
	F_WALL( "magic/f_wall", 18, 38, 16, 16, 0.05f, 1.0f, 9.0f, 30.0f, 1, false ),
	F_METEOR( "magic/f_meteor", 44, 44, 4, 4, 0.045f, 0.5f, 22.0f, 22.0f, 1, false ),
	F_METEOR_HIT( "magic/f_meteor_hit", 116, 116, 18, 17, 0.036f, 0.8f, 58.0f, 58.0f, 1, false ),
	I_BOLT( "magic/i_bolt", 32, 32, 4, 4, 0.05f, 1.0f, 16.0f, 16.0f, 17, false ),
	I_HIT( "magic/i_hit", 40, 40, 12, 12, 0.036f, 1.0f, 20.0f, 20.0f, 1, false ),
	I_FREEZE( "magic/i_freeze", 40, 52, 18, 18, 0.04f, 1.0f, 20.0f, 33.0f, 1, false ),
	I_STORM( "magic/i_storm", 92, 92, 18, 18, 0.045f, 1.0f, 46.0f, 46.0f, 1, false ),
	S_HIT( "magic/s_hit", 44, 44, 9, 9, 0.036f, 1.0f, 22.0f, 22.0f, 1, false ),
	S_STRIKE( "magic/s_strike", 48, 130, 11, 11, 0.034f, 1.0f, 24.0f, 115.0f, 1, false ),
	S_VEIL( "magic/s_veil", 44, 48, 16, 16, 0.04f, 1.0f, 22.0f, 24.0f, 1, false ),
	S_AURA( "magic/s_aura", 32, 36, 8, 8, 0.09f, 1.0f, 16.0f, 18.0f, 1, false ),
	S_ORB( "magic/s_orb", 44, 44, 10, 10, 0.055f, 0.85f, 22.0f, 22.0f, 1, false ),
	E_BOLT( "magic/e_bolt", 30, 30, 8, 8, 0.045f, 0.4f, 15.0f, 15.0f, 17, false ),
	E_HIT( "magic/e_hit", 48, 44, 12, 12, 0.038f, 0.4f, 24.0f, 22.0f, 1, false ),
	E_GRASP( "magic/e_grasp", 36, 44, 18, 18, 0.042f, 0.15f, 18.0f, 31.0f, 1, false ),
	E_ARMOR( "magic/e_armor", 48, 52, 16, 16, 0.042f, 0.4f, 24.0f, 26.0f, 1, false ),
	E_QUAKE( "magic/e_quake", 148, 148, 14, 13, 0.042f, 0.4f, 74.0f, 74.0f, 1, false ),
	T_BOLT( "magic/t_bolt", 36, 36, 4, 4, 0.045f, 0.55f, 18.0f, 18.0f, 17, false ),
	T_HIT( "magic/t_hit", 36, 36, 9, 9, 0.034f, 1.0f, 18.0f, 18.0f, 1, false ),
	T_SKIN( "magic/t_skin", 40, 48, 16, 16, 0.038f, 0.55f, 20.0f, 24.0f, 1, false ),
	T_ORBIT( "magic/t_orbit", 24, 24, 4, 4, 0.06f, 0.55f, 12.0f, 12.0f, 17, false ),
	T_RINGCUT( "magic/t_ringcut", 56, 44, 9, 9, 0.034f, 1.0f, 28.0f, 22.0f, 1, false ),
	T_FALL( "magic/t_fall", 16, 48, 3, 3, 0.05f, 0.55f, 8.0f, 45.0f, 1, false ),
	T_LAND( "magic/t_land", 28, 20, 9, 9, 0.036f, 1.0f, 14.0f, 13.0f, 1, false ),
	I_NOVA( "magic/i_nova", 92, 92, 22, 22, 0.04f, 0.55f, 46.0f, 46.0f, 1, false ),
	I_SPIKE_A( "magic/i_spike_a", 28, 32, 17, 17, 0.042f, 0.12f, 14.0f, 24.0f, 1, false ),
	I_SPIKE_B( "magic/i_spike_b", 28, 32, 17, 17, 0.042f, 0.12f, 14.0f, 24.0f, 1, false ),
	I_SPIKE_C( "magic/i_spike_c", 28, 32, 17, 17, 0.042f, 0.12f, 14.0f, 24.0f, 1, false ),
	W_BOLT( "magic/w_bolt", 52, 52, 6, 6, 0.035f, 0.45f, 26.0f, 26.0f, 17, false ),
	W_HIT( "magic/w_hit", 48, 48, 12, 12, 0.034f, 0.5f, 24.0f, 24.0f, 1, false ),
	W_GUST( "magic/w_gust", 110, 110, 15, 15, 0.036f, 0.45f, 41.0f, 41.0f, 17, false ),
	W_GUSTS( "magic/w_gusts", 72, 72, 15, 15, 0.036f, 0.45f, 27.0f, 27.0f, 17, false ),
	W_WALK( "magic/w_walk", 48, 56, 20, 20, 0.036f, 0.45f, 24.0f, 41.0f, 1, false ),
	W_TYPHOON( "magic/w_typhoon", 124, 124, 26, 16, 0.04f, 0.35f, 62.0f, 62.0f, 1, false ),
	W_TORNADO( "magic/w_tornado", 92, 106, 26, 22, 0.04f, 0.4f, 46.0f, 95.0f, 1, false ),
	C_STAR( "magic/c_star", 24, 60, 5, 5, 0.045f, 0.8f, 12.0f, 49.0f, 1, false ),
	C_HIT( "magic/c_hit", 52, 52, 15, 15, 0.036f, 0.85f, 26.0f, 26.0f, 1, false ),
	C_SKY( "magic/c_sky", 26, 24, 12, 12, 0.09f, 0.75f, 13.0f, 13.0f, 1, false ),
	C_BEAM( "magic/c_beam", 28, 28, 13, 13, 0.038f, 0.7f, 14.0f, 14.0f, 17, false ),
	C_GLINT( "magic/c_glint", 16, 16, 14, 14, 0.045f, 0.9f, 8.0f, 8.0f, 1, false ),
	C_SHOT( "magic/c_shot", 28, 28, 5, 5, 0.045f, 0.85f, 14.0f, 14.0f, 17, false ),
	C_VEIL( "magic/c_veil", 52, 56, 22, 22, 0.036f, 0.8f, 26.0f, 28.0f, 1, false ),
	C_NOVA( "magic/c_nova", 72, 72, 21, 21, 0.038f, 0.5f, 36.0f, 36.0f, 1, false ),
	D_HAND( "magic/d_hand", 44, 58, 22, 22, 0.038f, 0.55f, 22.0f, 45.0f, 1, false ),
	D_HIT( "magic/d_hit", 44, 44, 13, 13, 0.036f, 0.6f, 22.0f, 22.0f, 1, false ),
	D_SOUL( "magic/d_soul", 28, 28, 6, 6, 0.05f, 0.8f, 14.0f, 14.0f, 17, false ),
	D_SIPHON( "magic/d_siphon", 24, 24, 12, 12, 0.04f, 0.7f, 12.0f, 12.0f, 1, false ),
	D_ABSORB( "magic/d_absorb", 48, 52, 18, 18, 0.036f, 0.7f, 24.0f, 26.0f, 1, false ),
	D_WAIL( "magic/d_wail", 124, 124, 20, 16, 0.042f, 0.5f, 62.0f, 62.0f, 1, false ),
	D_DREAD( "magic/d_dread", 28, 30, 20, 20, 0.045f, 0.75f, 14.0f, 23.0f, 1, false ),
	D_ECLIPSE( "magic/d_eclipse", 124, 124, 30, 16, 0.042f, 0.55f, 62.0f, 62.0f, 1, false ),
	F_CORE( "magic/f_core", 72, 72, 19, 19, 0.036f, 0.7f, 36.0f, 36.0f, 1, false ),
	F_CLOAK( "magic/f_cloak", 40, 48, 10, 10, 0.07f, 0.55f, 20.0f, 32.0f, 1, false ),
	F_INFERNO( "magic/f_inferno", 148, 148, 22, 13, 0.042f, 0.55f, 74.0f, 74.0f, 1, false ),
	F_PHOENIX( "magic/f_phoenix", 72, 72, 8, 8, 0.05f, 0.6f, 36.0f, 36.0f, 17, false ),
	I_FALL( "magic/i_fall", 24, 68, 3, 3, 0.05f, 0.2f, 12.0f, 63.0f, 1, false ),
	I_GUARD( "magic/i_guard", 40, 44, 18, 18, 0.04f, 0.35f, 20.0f, 22.0f, 1, false ),
	I_ORB( "magic/i_orb", 18, 18, 6, 6, 0.08f, 0.3f, 9.0f, 9.0f, 1, false ),
	I_TUSK( "magic/i_tusk", 44, 60, 20, 20, 0.042f, 0.12f, 22.0f, 50.0f, 1, false ),
	I_ZERO( "magic/i_zero", 148, 148, 24, 13, 0.042f, 0.22f, 74.0f, 74.0f, 1, false ),
	S_BRAND( "magic/s_brand", 32, 24, 10, 10, 0.07f, 0.8f, 16.0f, 12.0f, 1, false ),
	S_SURGE( "magic/s_surge", 40, 52, 18, 18, 0.038f, 0.85f, 20.0f, 30.5f, 1, false ),
	S_SPEAR( "magic/s_spear", 72, 72, 5, 5, 0.04f, 0.85f, 36.0f, 36.0f, 17, false ),
	S_CLOUD( "magic/s_cloud", 100, 64, 14, 14, 0.08f, 0.8f, 50.0f, 32.0f, 1, false ),
	E_SPIKE_A( "magic/e_spike_a", 32, 36, 18, 18, 0.042f, 0.15f, 16.0f, 27.0f, 1, false ),
	E_SPIKE_B( "magic/e_spike_b", 32, 36, 18, 18, 0.042f, 0.15f, 16.0f, 27.0f, 1, false ),
	E_SAND( "magic/e_sand", 92, 92, 20, 20, 0.08f, 0.0f, 46.0f, 46.0f, 1, false ),
	E_SLIDE( "magic/e_slide", 120, 120, 13, 13, 0.055f, 0.2f, 39.0f, 39.0f, 17, false ),
	T_CHAIN( "magic/t_chain", 18, 18, 11, 11, 0.045f, 0.3f, 9.0f, 9.0f, 17, false ),
	T_GREAT( "magic/t_great", 52, 120, 4, 4, 0.045f, 0.35f, 26.0f, 115.0f, 1, false ),
	T_CRATER( "magic/t_crater", 76, 68, 18, 18, 0.038f, 0.6f, 38.0f, 34.0f, 1, false ),
	T_STORM( "magic/t_storm", 100, 80, 12, 12, 0.034f, 0.5f, 50.0f, 40.0f, 1, false ),
	W_LIFT( "magic/w_lift", 44, 84, 22, 22, 0.04f, 0.4f, 22.0f, 73.0f, 1, false ),
	W_WARD( "magic/w_ward", 36, 42, 12, 12, 0.06f, 0.35f, 18.0f, 21.5f, 1, false ),
	W_CUT( "magic/w_cut", 72, 72, 10, 10, 0.03f, 0.55f, 36.0f, 36.0f, 17, false ),
	W_EYE( "magic/w_eye", 148, 148, 22, 13, 0.042f, 0.3f, 74.0f, 74.0f, 1, false ),
	C_NEBULA( "magic/c_nebula", 92, 92, 20, 20, 0.09f, 0.5f, 46.0f, 46.0f, 1, false ),
	C_PENTA( "magic/c_penta", 104, 104, 26, 19, 0.038f, 0.75f, 52.0f, 52.0f, 1, false ),
	C_HOLE( "magic/c_hole", 148, 148, 32, 13, 0.042f, 0.6f, 74.0f, 74.0f, 1, false ),
	D_VEIL( "magic/d_veil", 36, 44, 20, 20, 0.042f, 0.4f, 18.0f, 24.0f, 1, false ),
	D_REAP( "magic/d_reap", 92, 92, 14, 14, 0.034f, 0.5f, 46.0f, 46.0f, 17, false ),
	D_NIGHT( "magic/d_night", 44, 44, 24, 24, 0.044f, 0.6f, 22.0f, 35.0f, 1, false ),
	Q_STREAM( "magic/q_stream", 22, 22, 9, 9, 0.03f, 0.5f, 11.0f, 11.0f, 17, false ),
	Q_HIT( "magic/q_hit", 52, 52, 13, 13, 0.034f, 0.45f, 26.0f, 30.0f, 1, false ),
	Q_WAVE( "magic/q_wave", 62, 62, 6, 6, 0.045f, 0.35f, 31.0f, 31.0f, 17, false ),
	Q_TIDAL( "magic/q_tidal", 104, 104, 6, 6, 0.05f, 0.35f, 52.0f, 52.0f, 17, false ),
	Q_CLEANSE( "magic/q_cleanse", 56, 64, 20, 20, 0.036f, 0.5f, 28.0f, 40.0f, 1, false ),
	Q_BUBBLE( "magic/q_bubble", 36, 38, 10, 10, 0.08f, 0.35f, 18.0f, 19.0f, 1, false ),
	Q_POP( "magic/q_pop", 60, 60, 12, 12, 0.032f, 0.45f, 30.0f, 30.0f, 1, false ),
	Q_POOL( "magic/q_pool", 92, 92, 18, 18, 0.06f, 0.15f, 46.0f, 46.0f, 1, false ),
	Q_HEAD( "magic/q_head", 38, 38, 4, 4, 0.07f, 0.3f, 19.0f, 19.0f, 17, false ),
	Q_BODY( "magic/q_body", 24, 24, 4, 4, 0.07f, 0.25f, 12.0f, 12.0f, 17, false ),
	Q_BODYM( "magic/q_bodym", 24, 24, 4, 4, 0.07f, 0.25f, 12.0f, 12.0f, 17, false ),
	Q_BODYS( "magic/q_bodys", 24, 24, 4, 4, 0.07f, 0.25f, 12.0f, 12.0f, 17, false ),
	N_ARC( "sword/n_arc", 62, 62, 9, 9, 0.03f, 1.0f, 31.0f, 31.0f, 9, true ),
	N_ARCB( "sword/n_arcb", 78, 78, 9, 9, 0.03f, 1.0f, 39.0f, 39.0f, 9, true ),
	N_THRUST( "sword/n_thrust", 58, 58, 9, 9, 0.03f, 1.0f, 11.0f, 11.0f, 9, false ),
	N_CUT( "sword/n_cut", 46, 46, 9, 9, 0.032f, 1.0f, 23.0f, 23.0f, 17, false ),
	N_BASH( "sword/n_bash", 46, 46, 11, 11, 0.032f, 1.0f, 23.0f, 23.0f, 9, false ),
	S_ARC( "sword/s_arc", 64, 64, 8, 8, 0.024f, 1.0f, 32.0f, 32.0f, 9, true ),
	S_CUT( "sword/s_cut", 52, 52, 8, 8, 0.026f, 1.0f, 26.0f, 26.0f, 17, false ),
	S_THRUST( "sword/s_thrust", 66, 66, 8, 8, 0.028f, 1.0f, 11.0f, 11.0f, 9, false ),
	E_ARC( "sword/e_arc", 68, 68, 12, 12, 0.028f, 1.0f, 34.0f, 34.0f, 9, true ),
	E_ARCB( "sword/e_arcb", 112, 112, 12, 12, 0.028f, 1.0f, 56.0f, 56.0f, 9, true ),
	E_LINE( "sword/e_line", 84, 84, 14, 14, 0.03f, 1.0f, 42.0f, 42.0f, 17, false ),
	E_LINES( "sword/e_lines", 52, 52, 14, 14, 0.03f, 1.0f, 26.0f, 26.0f, 17, false ),
	E_DRAW( "sword/e_draw", 20, 20, 7, 7, 0.03f, 1.0f, 10.0f, 10.0f, 1, false ),
	E_VOID( "sword/e_void", 108, 108, 16, 16, 0.034f, 0.5f, 54.0f, 54.0f, 17, false ),
	R_ARC( "sword/r_arc", 74, 74, 11, 11, 0.032f, 1.0f, 37.0f, 37.0f, 9, true ),
	R_ARCB( "sword/r_arcb", 94, 94, 11, 11, 0.032f, 1.0f, 47.0f, 47.0f, 9, true ),
	R_HIT( "sword/r_hit", 52, 52, 13, 13, 0.034f, 1.0f, 26.0f, 26.0f, 1, false ),
	R_CUT( "sword/r_cut", 46, 46, 9, 9, 0.032f, 1.0f, 23.0f, 23.0f, 17, false ),
	R_OATH( "sword/r_oath", 52, 56, 18, 18, 0.038f, 1.0f, 26.0f, 28.0f, 1, false ),
	R_WALL( "sword/r_wall", 68, 68, 20, 20, 0.038f, 1.0f, 34.0f, 34.0f, 1, false ),
	T_ARC( "sword/t_arc", 62, 62, 9, 9, 0.028f, 1.0f, 31.0f, 31.0f, 9, true ),
	T_CUT( "sword/t_cut", 46, 46, 9, 9, 0.03f, 1.0f, 23.0f, 23.0f, 17, false ),
	T_CROSS( "sword/t_cross", 58, 58, 12, 12, 0.03f, 1.0f, 29.0f, 29.0f, 17, false ),
	T_SPIN( "sword/t_spin", 74, 74, 13, 13, 0.032f, 1.0f, 37.0f, 37.0f, 1, false ),
	T_WHEEL( "sword/t_wheel", 22, 22, 6, 6, 0.028f, 1.0f, 11.0f, 11.0f, 1, false ),
	H_ARC( "sword/h_arc", 80, 80, 12, 12, 0.034f, 1.0f, 40.0f, 40.0f, 9, true ),
	H_ARCB( "sword/h_arcb", 104, 104, 12, 12, 0.034f, 1.0f, 52.0f, 52.0f, 9, true ),
	H_CUT( "sword/h_cut", 52, 52, 11, 11, 0.034f, 1.0f, 26.0f, 26.0f, 17, false ),
	H_RIFT( "sword/h_rift", 34, 34, 13, 13, 0.036f, 0.4f, 17.0f, 17.0f, 17, false ),
	H_SLAM( "sword/h_slam", 104, 104, 16, 16, 0.036f, 0.45f, 52.0f, 52.0f, 1, false ),
	H_BREAK( "sword/h_break", 38, 38, 13, 13, 0.036f, 1.0f, 19.0f, 19.0f, 1, false ),
	U_ARC( "sword/u_arc", 88, 88, 11, 11, 0.032f, 0.9f, 44.0f, 44.0f, 9, true ),
	U_CUT( "sword/u_cut", 58, 58, 10, 10, 0.032f, 0.9f, 29.0f, 29.0f, 17, false ),
	U_SHOCK( "sword/u_shock", 54, 46, 12, 12, 0.034f, 0.8f, 27.0f, 23.0f, 1, false ),
	U_WAVE( "sword/u_wave", 46, 46, 6, 6, 0.04f, 0.9f, 23.0f, 23.0f, 17, false ),
	U_FLARE( "sword/u_flare", 28, 34, 12, 12, 0.06f, 0.8f, 14.0f, 23.0f, 1, false ),
	R_JUDGE( "sword/r_judge", 60, 130, 18, 18, 0.036f, 0.7f, 30.0f, 107.0f, 1, false );

	public final String file;
	public final int w, h, count, cols, dirs;
	public final float dur, light, ox, oy;
	public final boolean mirror;

	FxSheet( String name, int w, int h, int count, int cols, float dur, float light, float ox, float oy, int dirs, boolean mirror ){
		file = "effects/" + name + ".png";
		this.w = w;
		this.h = h;
		this.count = count;
		this.cols = cols;
		this.dur = dur;
		this.light = light;
		this.ox = ox;
		this.oy = oy;
		this.dirs = dirs;
		this.mirror = mirror;
	}

	//학파의 마법진 (0 = 무색)
	public static FxSheet circle( int school ){ return values()[CIRCLE_ARCANE.ordinal() + school * 2]; }
	public static FxSheet hand( int school ){ return values()[HAND_ARCANE.ordinal() + school * 2]; }
}
