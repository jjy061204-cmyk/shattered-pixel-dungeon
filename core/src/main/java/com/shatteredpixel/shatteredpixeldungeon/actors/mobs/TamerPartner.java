/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머의 동료 몬스터
 *  - 쓰러뜨린 적은 잠깐 '쓰러진 기운'으로 남고, 테이밍 캡슐을 던져 잡을 수 있음
 *  - 잡힌 몬스터는 원래 모습·고유 능력을 그대로 지니고, 레벨(층이 깊을수록 높음)에 따라 능력치가 정해짐
 *  - 함께 싸워 경험치를 얻어 레벨이 오르고, 오를 때마다 훈련 점수로 기술을 배움. 희귀 몬스터는 전용 기술을 지님
 *  - 쓰러지면 죽지 않고 캡슐로 돌아가 쉼
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.Chasm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;

public class TamerPartner {

	public static final int MAX_LEVEL = 30;
	//동료의 근접 공격 피해를 Char.attack 에서 이미 키웠는지 (간접 피해와 겹쳐 키우지 않게)
	public static boolean MELEE = false;

	// ───────────────────────── 기술 ─────────────────────────

	//동료 유형: 근접형 · 원거리형 · 특수형 (유형마다 배우는 일반 기술이 다름)
	//모드: MID 중거리형(소환수) — SummonMob.MID_RANGE칸 안이면 쏘고, 붙으면 전용 근접 공격
	public enum Kind { MELEE, RANGED, SPECIAL, MID }

	//기술의 효과 틀 (기술은 틀 + 수치로 정의됨)
	public enum Tpl { STAT_ACC, STAT_EVA, STAT_DR, STAT_HP, ON_HIT, HIT_HEAL, HIT_EXTRA, LOW_HP_DMG, REFLECT, DMG_REDUCE,
		KNOCK, PULSE_DEBUFF, PULSE_DAMAGE, DASH, HEAL_SELF, HEAL_ALLY, BARRIER, BLINK, PULL, REGEN, RANGED_BONUS, BARRAGE,
		TAUNT, BONUS_VS,
		//모드: 소환수 계통 공용 기술 (주는 피해 +a)
		STAT_DMG,
		//고유 기술 전용 틀
		SUMMON, CLEAVE, CHAIN, EXECUTE, DOUBLE, KILL_HEAL, KILL_FRENZY, SPIT, SHIELD_TAMER, LAST_STAND, FAINT_BURST,
		THORN_AURA, MARK, STEALTH_KILL, HASTE_ON_HIT, AMBUSH, COUNTER, DEVOUR, STEAL, SHED,
		SPECIAL }

	private static final int M_ = 0xFF8A6A, D_ = 0x8AC8FF, H_ = 0x8AF08A, S_ = 0xC8A0FF, R_ = 0xFFC86A, U_ = 0xFFFFFF, G_ = 0xFFD84A;

	public enum Skill {
		// ── 근접형 일반 기술
		TACKLE( 1, 1, Tpl.KNOCK, 0.36f, 0, 6, null, BuffIndicator.DUEL_BRAWL, M_ ),
		HARDEN( 1, 1, Tpl.STAT_DR, 2, 4, 0, null, BuffIndicator.ARMOR, D_ ),
		FANG( 4, 2, Tpl.ON_HIT, 0.24f, 0, 0, Bleeding.class, BuffIndicator.BLEEDING, M_ ),
		CHARGE( 8, 2, Tpl.DASH, 4, 1.04f, 16, null, BuffIndicator.MOMENTUM, M_ ),
		THORNS( 12, 2, Tpl.REFLECT, 0.15f, 0, 0, null, BuffIndicator.THORNS, D_ ),
		DRAIN( 16, 3, Tpl.HIT_HEAL, 0.09f, 0, 0, null, BuffIndicator.HEART, H_ ),
		FRENZY( 18, 3, Tpl.LOW_HP_DMG, 0.21f, 0, 0, null, BuffIndicator.RAGE, M_ ),
		QUAKE( 22, 3, Tpl.PULSE_DAMAGE, 1, 0.7f, 23, Paralysis.class, BuffIndicator.DAZE, M_ ),
		// ── 원거리형 일반 기술
		FOCUS( 1, 1, Tpl.STAT_ACC, 3, 3, 0, null, BuffIndicator.TARGETED, R_ ),
		AGILITY( 1, 1, Tpl.STAT_EVA, 3, 3, 0, null, BuffIndicator.DUEL_EVASIVE, D_ ),
		MARKSMAN( 4, 2, Tpl.RANGED_BONUS, 0.18f, 3, 0, null, BuffIndicator.MARK, R_ ),
		RECOVER( 6, 2, Tpl.HEAL_SELF, 0.4f, 0.24f, 39, null, BuffIndicator.HEALING, H_ ),
		BARRAGE( 8, 2, Tpl.BARRAGE, 1.35f, 0, 12, null, BuffIndicator.THROWN_WEP, R_ ),
		SHIELD( 12, 2, Tpl.BARRIER, 0.12f, 0, 35, null, BuffIndicator.ARMOR, S_ ),
		VULN_SHOT( 16, 3, Tpl.ON_HIT, 0.24f, 3, 0, Vulnerable.class, BuffIndicator.VULNERABLE, R_ ),
		// ── 특수형 일반 기술
		HOWL( 1, 1, Tpl.PULSE_DEBUFF, 3, 6, 30, Weakness.class, BuffIndicator.TERROR, S_ ),
		MEND( 6, 2, Tpl.HEAL_ALLY, 0.1f, 0, 26, null, BuffIndicator.HERB_HEALING, H_ ),
		SNARE( 10, 2, Tpl.PULSE_DEBUFF, 2, 4, 22, Cripple.class, BuffIndicator.CRIPPLE, S_ ),
		HEX_AURA( 14, 2, Tpl.PULSE_DEBUFF, 3, 5, 27, Hex.class, BuffIndicator.HEX, S_ ),

		// ── 몬스터마다 고유한 기술 (종마다 3개, 레벨 5·12·20). gen.py 로 만든 표: 전용 아이콘 번호와 빛깔
		RAT_SWARM( Tpl.SUMMON, 2, 8, 30, null, 0, 0xB49A7A ),
		RAT_GNAW( Tpl.ON_HIT, 0.24f, 3, 0, Vulnerable.class, 1, 0xE8E0C8 ),
		RAT_SCAVENGE( Tpl.KILL_HEAL, 0.09f, 0, 0, null, 2, 0xF0C848 ),
		SNAKE_VENOM( Tpl.ON_HIT, 0.32f, 0, 0, Poison.class, 3, 0x80E060 ),
		SNAKE_COIL( Tpl.COUNTER, 0.21f, 0.52f, 0, null, 4, 0xA0C050 ),
		SNAKE_SHED( Tpl.SHED, 0.35f, 0.21f, 40, null, 5, 0xD8E8A0 ),
		GNOLL_SPEAR( Tpl.CLEAVE, 0.3f, 0, 0, null, 6, 0xD8B070 ),
		GNOLL_YELL( Tpl.PULSE_DEBUFF, 2, 3, 38, Terror.class, 7, 0xF09050 ),
		GNOLL_HUNT( Tpl.MARK, 0.15f, 6, 0, null, 8, 0xE06040 ),
		CRAB_PINCH( Tpl.ON_HIT, 0.32f, 3, 0, Cripple.class, 9, 0xF07050 ),
		CRAB_REGROW( Tpl.REGEN, 3, 0, 0, null, 10, 0x70E0A0 ),
		CRAB_BUBBLE( Tpl.BARRIER, 0.12f, 0, 28, null, 11, 0x80C8FF ),
		SLIME_DEVOUR( Tpl.DEVOUR, 1, 2, 0, null, 12, 0x60D070 ),
		SLIME_SPRAY( Tpl.PULSE_DEBUFF, 1, 3, 18, Cripple.class, 13, 0x90E080 ),
		SLIME_SPLIT( Tpl.SUMMON, 1, 10, 30, null, 14, 0x50B060 ),
		GSLIME_ENGULF( Tpl.ON_HIT, 0.12f, 2, 0, Paralysis.class, 15, 0x40C060 ),
		GSLIME_QUAKE( Tpl.PULSE_DAMAGE, 1, 0.77f, 18, Cripple.class, 16, 0x70E090 ),
		GSLIME_MITOSIS( Tpl.SUMMON, 2, 10, 35, null, 17, 0x30A050 ),
		SKEL_RATTLE( Tpl.PULSE_DEBUFF, 2, 3, 30, Terror.class, 18, 0xE8E8E0 ),
		SKEL_UNDYING( Tpl.LAST_STAND, 0, 2, 0, null, 19, 0xD0C8B0 ),
		SKEL_EXECUTE( Tpl.EXECUTE, 0.3f, 0.3f, 0, null, 20, 0xC0C0D0 ),
		THIEF_PICK( Tpl.STEAL, 0.15f, 0, 0, null, 21, 0xFFD040 ),
		THIEF_FEINT( Tpl.ON_HIT, 0.18f, 2, 0, Vertigo.class, 22, 0xC0A0F0 ),
		THIEF_VANISH( Tpl.STEALTH_KILL, 0, 3, 0, null, 23, 0x9090A0 ),
		DM100_CHAIN( Tpl.CHAIN, 0.24f, 0.35f, 0, null, 24, 0x80D0FF ),
		DM100_SURGE( Tpl.ON_HIT, 0.09f, 1, 0, Paralysis.class, 25, 0xFFF080 ),
		DM100_CIRCUIT( Tpl.BARRIER, 0.12f, 0, 35, null, 26, 0x60A0E0 ),
		GUARD_TAUNT( Tpl.TAUNT, 4, 0, 15, null, 27, 0xE0B060 ),
		GUARD_PRESS( Tpl.ON_HIT, 0.09f, 1, 0, Paralysis.class, 28, 0xA08060 ),
		GUARD_ESCORT( Tpl.SHIELD_TAMER, 0.09f, 0, 35, null, 29, 0x7090D0 ),
		BAT_DIVE( Tpl.DASH, 4, 1.04f, 16, null, 30, 0x9070B0 ),
		BAT_FLUTTER( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 31, 0xB090D0 ),
		BAT_SONIC( Tpl.PULSE_DEBUFF, 2, 3, 27, Vertigo.class, 32, 0xD0B0FF ),
		BRUTE_MENACE( Tpl.ON_HIT, 0.12f, 3, 0, Terror.class, 33, 0xE05030 ),
		BRUTE_STOMP( Tpl.KNOCK, 0.42f, 0, 8, null, 34, 0xA06040 ),
		BRUTE_RAMPAGE( Tpl.KILL_FRENZY, 0.09f, 10, 0, null, 35, 0xFF7030 ),
		SHAMAN_FOCUS( Tpl.RANGED_BONUS, 0.15f, 1, 0, null, 36, 0xE0A060 ),
		SHAMAN_CHANT( Tpl.PULSE_DEBUFF, 2, 3, 27, Vertigo.class, 37, 0xF0C0E0 ),
		SHAMAN_TWIN( Tpl.DOUBLE, 0.17f, 0.42f, 0, null, 38, 0xFF80A0 ),
		SPIN_SILK( Tpl.BARRIER, 0.12f, 0, 35, null, 39, 0xE8E8F0 ),
		SPIN_PREY( Tpl.BONUS_VS, 0.18f, 0, 0, Poison.class, 40, 0x9060A0 ),
		SPIN_AMBUSH( Tpl.AMBUSH, 0.3f, 0, 0, null, 41, 0x70E070 ),
		DM200_PLATE( Tpl.STAT_DR, 4, 3, 0, null, 42, 0xA0A8B8 ),
		DM200_REPAIR( Tpl.HEAL_SELF, 0.4f, 0.21f, 39, null, 43, 0xD0D0D0 ),
		DM200_RAM( Tpl.DASH, 4, 1.04f, 18, Paralysis.class, 44, 0x8090A0 ),
		ELEM_BURST( Tpl.PULSE_DAMAGE, 1, 0.63f, 20, null, 45, 0xFF9040 ),
		ELEM_ARMOR( Tpl.BARRIER, 0.12f, 0, 35, null, 46, 0x80E0FF ),
		ELEM_AURA( Tpl.THORN_AURA, 0.21f, 0, 0, null, 47, 0xFFC060 ),
		MONK_PRESSURE( Tpl.ON_HIT, 0.07f, 1, 0, Paralysis.class, 48, 0xF0D090 ),
		MONK_COMBO( Tpl.DOUBLE, 0.17f, 0.42f, 0, null, 49, 0xE0A050 ),
		MONK_MEDITATE( Tpl.HEAL_SELF, 0.5f, 0.21f, 32, null, 50, 0xF0A0C0 ),
		WARLOCK_HEX( Tpl.ON_HIT, 0.24f, 4, 0, Hex.class, 51, 0xB060F0 ),
		WARLOCK_SIPHON( Tpl.HIT_HEAL, 0.09f, 0, 0, null, 52, 0xD03050 ),
		WARLOCK_CURSE( Tpl.FAINT_BURST, 1.05f, 0, 0, null, 53, 0x8040C0 ),
		GOLEM_GUARD( Tpl.TAUNT, 4, 0, 15, null, 54, 0xC0A080 ),
		GOLEM_STONE( Tpl.DMG_REDUCE, 0.12f, 0, 0, null, 55, 0xA09080 ),
		GOLEM_SLAM( Tpl.PULSE_DAMAGE, 1, 0.7f, 20, Paralysis.class, 56, 0xE0C090 ),
		SUCC_ADORE( Tpl.BONUS_VS, 0.21f, 0, 0, Charm.class, 57, 0xFF70B0 ),
		SUCC_DANCE( Tpl.PULSE_DEBUFF, 2, 3, 27, Vertigo.class, 58, 0xFFA0D0 ),
		SUCC_KISS( Tpl.HEAL_ALLY, 0.1f, 0, 26, null, 59, 0xFF4080 ),
		EYE_PIERCE( Tpl.RANGED_BONUS, 0.18f, 3, 0, null, 60, 0xFF6060 ),
		EYE_DREAD( Tpl.PULSE_DEBUFF, 3, 3, 30, Terror.class, 61, 0xE04040 ),
		EYE_MARK( Tpl.MARK, 0.15f, 6, 0, null, 62, 0xFFA040 ),
		SCORP_STING( Tpl.ON_HIT, 0.32f, 0, 0, Poison.class, 63, 0xC080FF ),
		SCORP_SPINES( Tpl.REFLECT, 0.12f, 0, 0, null, 64, 0xA060D0 ),
		SCORP_SNIPE( Tpl.RANGED_BONUS, 0.18f, 3, 0, null, 65, 0xFFE080 ),
		RIP_HUNT( Tpl.BONUS_VS, 0.21f, 0, 0, Bleeding.class, 66, 0xE03030 ),
		RIP_THIRST( Tpl.KILL_HEAL, 0.12f, 0, 0, null, 67, 0xC02040 ),
		RIP_FURY( Tpl.LOW_HP_DMG, 0.24f, 0, 0, null, 68, 0xFF5020 ),
		SCOUT_STEP( Tpl.STAT_EVA, 4, 3, 0, null, 69, 0xC0D0A0 ),
		SCOUT_AMBUSH( Tpl.AMBUSH, 0.24f, 0, 0, null, 70, 0xD0B060 ),
		SCOUT_CHASE( Tpl.DASH, 4, 0.96f, 16, null, 71, 0xE0A060 ),
		JAV_PRACTICE( Tpl.RANGED_BONUS, 0.15f, 2, 0, null, 72, 0xD0B080 ),
		JAV_PIERCE( Tpl.ON_HIT, 0.28f, 0, 0, Bleeding.class, 73, 0xE05050 ),
		JAV_VOLLEY( Tpl.DOUBLE, 0.17f, 0.42f, 0, null, 74, 0xF0D090 ),
		SCRAP_SPIKES( Tpl.REFLECT, 0.12f, 0, 0, null, 75, 0xA0A0A0 ),
		SCRAP_SWING( Tpl.KNOCK, 0.42f, 0, 8, null, 76, 0xB08060 ),
		SCRAP_BLAST( Tpl.FAINT_BURST, 1.4f, 0, 0, null, 77, 0xFFA030 ),
		CENT_PHALANX( Tpl.SHIELD_TAMER, 0.09f, 0, 35, null, 78, 0xD0A040 ),
		CENT_ORDER( Tpl.DASH, 4, 1.04f, 16, null, 79, 0xE06030 ),
		CENT_WARCRY( Tpl.PULSE_DEBUFF, 3, 5, 30, Weakness.class, 80, 0xF0B050 ),
		KNIGHT_VALOR( Tpl.TAUNT, 4, 0, 15, null, 81, 0xC0C8E0 ),
		KNIGHT_CHARGE( Tpl.DASH, 4, 1.12f, 16, null, 82, 0xA0B0D0 ),
		KNIGHT_CLEAVE( Tpl.CLEAVE, 0.36f, 0, 0, null, 83, 0xE0E8FF ),
		BRIDE_NIGHT( Tpl.STEALTH_KILL, 0, 3, 0, null, 84, 0xB080FF ),
		BRIDE_ADORE( Tpl.BONUS_VS, 0.21f, 0, 0, Charm.class, 85, 0xE03060 ),
		BRIDE_VEIL( Tpl.BARRIER, 0.12f, 0, 35, null, 86, 0x6040A0 ),
		STATUE_GUARD( Tpl.TAUNT, 4, 0, 15, null, 87, 0xC0C0B0 ),
		STATUE_STONE( Tpl.DMG_REDUCE, 0.09f, 0, 0, null, 88, 0xB0B0A0 ),
		STATUE_RIPOSTE( Tpl.COUNTER, 0.21f, 0.59f, 0, null, 89, 0xE0E0D0 ),
		MIMIC_GULP( Tpl.DEVOUR, 1, 2, 0, null, 90, 0xE0A040 ),
		MIMIC_LID( Tpl.BARRIER, 0.15f, 0, 35, null, 91, 0xC08030 ),
		MIMIC_SNAP( Tpl.AMBUSH, 0.36f, 0, 0, null, 92, 0xF0F0F0 ),
		WRAITH_CHILL( Tpl.ON_HIT, 0.24f, 3, 0, Chill.class, 93, 0xA0E0FF ),
		WRAITH_WAIL( Tpl.PULSE_DEBUFF, 2, 3, 30, Terror.class, 94, 0xD0D0F0 ),
		WRAITH_SIPHON( Tpl.HIT_HEAL, 0.12f, 0, 0, null, 95, 0x90C0FF ),
		PIR_BITE( Tpl.ON_HIT, 0.28f, 0, 0, Bleeding.class, 96, 0xF08060 ),
		PIR_FRENZY( Tpl.BONUS_VS, 0.18f, 0, 0, Bleeding.class, 97, 0xE04050 ),
		PIR_FEAST( Tpl.KILL_FRENZY, 0.07f, 8, 0, null, 98, 0xF0E0D0 ),
		CG_SHARDS( Tpl.PULSE_DAMAGE, 1, 0.56f, 20, null, 99, 0x80F0F0 ),
		CG_MIRROR( Tpl.REFLECT, 0.15f, 0, 0, null, 100, 0xC0FFFF ),
		CG_REFORM( Tpl.LAST_STAND, 0, 2, 0, null, 101, 0x60D0E0 ),
		CW_PRISM( Tpl.RANGED_BONUS, 0.15f, 2, 0, null, 102, 0xF0F0FF ),
		CW_FLASH( Tpl.ON_HIT, 0.15f, 2, 0, Blindness.class, 103, 0xFFFFA0 ),
		CW_REFRACT( Tpl.CHAIN, 0.24f, 0.35f, 0, null, 104, 0xA0FFE0 ),
		GG_RIPOSTE( Tpl.COUNTER, 0.21f, 0.52f, 0, null, 105, 0xC0A060 ),
		GG_THRUST( Tpl.HIT_EXTRA, 0.3f, 0.3f, 0, null, 106, 0xE0C080 ),
		GG_SHOUT( Tpl.PULSE_DEBUFF, 2, 4, 30, Weakness.class, 107, 0xD09050 ),
		SAP_TREMOR( Tpl.PULSE_DAMAGE, 1, 0.63f, 20, Cripple.class, 108, 0xC09060 ),
		SAP_ROCK( Tpl.SPIT, 5, 0.7f, 6, Cripple.class, 109, 0xA08870 ),
		SAP_PICK( Tpl.ON_HIT, 0.24f, 3, 0, Vulnerable.class, 110, 0xB0B0C0 ),
		GEN_M_SMASH( Tpl.HIT_EXTRA, 0.3f, 0.3f, 0, null, 111, 0xE0A070 ),
		GEN_M_GRIT( Tpl.LOW_HP_DMG, 0.18f, 0, 0, null, 112, 0xFF6040 ),
		GEN_M_TOUGH( Tpl.STAT_HP, 0.15f, 0, 0, null, 113, 0x60E080 ),
		GEN_R_AIM( Tpl.RANGED_BONUS, 0.15f, 2, 0, null, 114, 0xE0E080 ),
		GEN_R_HARASS( Tpl.ON_HIT, 0.24f, 3, 0, Cripple.class, 115, 0xA0A0C0 ),
		GEN_R_GUARD( Tpl.BARRIER, 0.12f, 0, 35, null, 116, 0x80B0FF ),
		GEN_S_CONFUSE( Tpl.PULSE_DEBUFF, 2, 3, 27, Vertigo.class, 117, 0xD0A0F0 ),
		GEN_S_MEND( Tpl.HEAL_SELF, 0.4f, 0.21f, 32, null, 118, 0x70F070 ),
		GEN_S_DODGE( Tpl.STAT_EVA, 4, 3, 0, null, 119, 0xC0E0F0 ),

		// ── 소환사의 소환수 고유 기술 (종마다 5개, 레벨 3·8·14·20·26). uskills/gen_summon.py 로 만든 표
		SMS_SLIME_BOUNCE( Tpl.KNOCK, 0.23f, 0, 7, null, 120, 0x7CD060 ),
		SMS_SLIME_JELLY( Tpl.DMG_REDUCE, 0.07f, 0, 0, null, 121, 0x90E080 ),
		SMS_SLIME_STICK( Tpl.ON_HIT, 0.24f, 2, 0, Cripple.class, 122, 0x60C050 ),
		SMS_SLIME_REFORM( Tpl.REGEN, 4, 0, 0, null, 123, 0xA0F080 ),
		SMS_SLIME_SPLASH( Tpl.PULSE_DAMAGE, 1, 0.45f, 23, Cripple.class, 124, 0x50B040 ),
		SMS_BSLIME_CHILL( Tpl.ON_HIT, 0.24f, 3, 0, Chill.class, 125, 0x8AC8FF ),
		SMS_BSLIME_FROST( Tpl.DMG_REDUCE, 0.07f, 0, 0, null, 126, 0xA8DCFF ),
		SMS_BSLIME_RIPPLE( Tpl.PULSE_DEBUFF, 2, 2, 29, Chill.class, 127, 0x70B0F0 ),
		SMS_BSLIME_DEW( Tpl.HEAL_SELF, 0.3f, 0.21f, 41, null, 128, 0xC0E8FF ),
		SMS_BSLIME_SHELL( Tpl.BARRIER, 0.1f, 0, 37, null, 129, 0x5A96E0 ),
		SMS_RSLIME_EMBER( Tpl.ON_HIT, 0.16f, 0, 0, Burning.class, 130, 0xF07050 ),
		SMS_RSLIME_WARM( Tpl.STAT_HP, 0.08f, 0, 0, null, 131, 0xFF9A70 ),
		SMS_RSLIME_FLARE( Tpl.PULSE_DAMAGE, 1, 0.45f, 25, Burning.class, 132, 0xE04830 ),
		SMS_RSLIME_RAGE( Tpl.LOW_HP_DMG, 0.14f, 0, 0, null, 133, 0xFF6040 ),
		SMS_RSLIME_POP( Tpl.FAINT_BURST, 0.82f, 0, 0, null, 134, 0xFFB060 ),
		SMS_KSLIME_SHADE( Tpl.ON_HIT, 0.24f, 3, 0, Weakness.class, 135, 0x8070A8 ),
		SMS_KSLIME_GULP( Tpl.DEVOUR, 1, 2, 0, null, 136, 0x605080 ),
		SMS_KSLIME_DIM( Tpl.STAT_EVA, 2, 3, 0, null, 137, 0x9080B0 ),
		SMS_KSLIME_DREAD( Tpl.PULSE_DEBUFF, 2, 2, 34, Blindness.class, 138, 0x504070 ),
		SMS_KSLIME_SIPHON( Tpl.HIT_HEAL, 0.06f, 0, 0, null, 139, 0xC04060 ),
		SMS_GOB_STAB( Tpl.HIT_EXTRA, 0.26f, 0.23f, 0, null, 140, 0xA8D070 ),
		SMS_GOB_FILCH( Tpl.STEAL, 0.15f, 0, 0, null, 141, 0xFFD040 ),
		SMS_GOB_DODGE( Tpl.STAT_EVA, 2, 3, 0, null, 142, 0xC0E090 ),
		SMS_GOB_GANG( Tpl.BONUS_VS, 0.14f, 0, 0, Cripple.class, 143, 0x90C060 ),
		SMS_GOB_FLEE( Tpl.STEALTH_KILL, 0, 3, 0, null, 144, 0x708060 ),
		SMS_EWISP_PEBBLE( Tpl.SPIT, 4, 0.45f, 9, null, 145, 0xC09A68 ),
		SMS_EWISP_HARD( Tpl.STAT_DR, 2, 3, 0, null, 146, 0xB08A58 ),
		SMS_EWISP_MOSS( Tpl.REGEN, 5, 0, 0, null, 147, 0x80B060 ),
		SMS_EWISP_TREMOR( Tpl.PULSE_DAMAGE, 1, 0.41f, 25, Cripple.class, 148, 0xA07848 ),
		SMS_EWISP_GUARD( Tpl.SHIELD_TAMER, 0.07f, 0, 40, null, 149, 0xD0A878 ),
		SMS_FAIRY_DUST( Tpl.PULSE_DEBUFF, 2, 2, 31, Vertigo.class, 150, 0xFFF0A0 ),
		SMS_FAIRY_MEND( Tpl.HEAL_ALLY, 0.07f, 0, 28, null, 151, 0xA0F0A0 ),
		SMS_FAIRY_FLIT( Tpl.STAT_EVA, 3, 3, 0, null, 152, 0xC0F0FF ),
		SMS_FAIRY_BLESS( Tpl.SHIELD_TAMER, 0.07f, 0, 37, null, 153, 0xFFE0F0 ),
		SMS_FAIRY_PRANK( Tpl.ON_HIT, 0.2f, 2, 0, Blindness.class, 154, 0xF0D0FF ),
		SMS_MUD_SQUELCH( Tpl.ON_HIT, 0.24f, 3, 0, Cripple.class, 155, 0xA07850 ),
		SMS_MUD_THICK( Tpl.STAT_HP, 0.1f, 0, 0, null, 156, 0x907048 ),
		SMS_MUD_MIRE( Tpl.PULSE_DEBUFF, 2, 2, 31, Roots.class, 157, 0x806040 ),
		SMS_MUD_PATCH( Tpl.HEAL_SELF, 0.3f, 0.21f, 44, null, 158, 0xB08860 ),
		SMS_MUD_SLAM( Tpl.KNOCK, 0.27f, 0, 8, null, 159, 0x704E30 ),
		SMS_RAB_GORE( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 160, 0xF0E0A0 ),
		SMS_RAB_HOP( Tpl.DASH, 4, 0.88f, 16, null, 161, 0xF8F0E8 ),
		SMS_RAB_EARS( Tpl.STAT_EVA, 3, 3, 0, null, 162, 0xF0C0C8 ),
		SMS_RAB_KICK( Tpl.KNOCK, 0.23f, 0, 7, null, 163, 0xE8D8C8 ),
		SMS_RAB_RUSH( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 164, 0xFFF0D0 ),
		SMS_MUSH_SPORE( Tpl.ON_HIT, 0.24f, 0, 0, Poison.class, 165, 0xD05040 ),
		SMS_MUSH_CAP( Tpl.STAT_DR, 2, 3, 0, null, 166, 0xE07060 ),
		SMS_MUSH_CLOUD( Tpl.PULSE_DEBUFF, 2, 0, 31, Poison.class, 167, 0xB06050 ),
		SMS_MUSH_ROOT( Tpl.REGEN, 5, 0, 0, null, 168, 0xF0D8B0 ),
		SMS_MUSH_SLEEP( Tpl.ON_HIT, 0.12f, 1, 0, Paralysis.class, 169, 0xF0A0A0 ),
		SMS_FLY_GLOW( Tpl.RANGED_BONUS, 0.1f, 2, 0, null, 170, 0xFFF080 ),
		SMS_FLY_DAZZLE( Tpl.ON_HIT, 0.2f, 2, 0, Blindness.class, 171, 0xFFFFC0 ),
		SMS_FLY_FLUTTER( Tpl.STAT_EVA, 3, 3, 0, null, 172, 0xE0F0FF ),
		SMS_FLY_SWARM( Tpl.BARRAGE, 1.21f, 0, 14, null, 173, 0xFFE060 ),
		SMS_FLY_LANTERN( Tpl.HEAL_ALLY, 0.06f, 0, 30, null, 174, 0xFFD8A0 ),
		SMS_SGOLEM_WALL( Tpl.TAUNT, 4, 0, 15, null, 175, 0xB0B4C0 ),
		SMS_SGOLEM_PLATE( Tpl.STAT_DR, 3, 3, 0, null, 176, 0xA0A4B0 ),
		SMS_SGOLEM_SLAM( Tpl.PULSE_DAMAGE, 1, 0.49f, 23, Paralysis.class, 177, 0x8890A0 ),
		SMS_SGOLEM_RUNE( Tpl.BARRIER, 0.1f, 0, 39, null, 178, 0x70C8FF ),
		SMS_SGOLEM_GRIND( Tpl.DMG_REDUCE, 0.07f, 0, 0, null, 179, 0xC8CCD8 ),
		SMS_KOB_SPEAR( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 180, 0xE08050 ),
		SMS_KOB_PACK( Tpl.BONUS_VS, 0.14f, 0, 0, Bleeding.class, 181, 0xD06040 ),
		SMS_KOB_TRAP( Tpl.ON_HIT, 0.16f, 2, 0, Roots.class, 182, 0xB08060 ),
		SMS_KOB_SCALES( Tpl.STAT_DR, 2, 3, 0, null, 183, 0xC07048 ),
		SMS_KOB_FRENZY( Tpl.KILL_FRENZY, 0.06f, 8, 0, null, 184, 0xF09060 ),
		SMS_GSHA_FIRE( Tpl.ON_HIT, 0.14f, 0, 0, Burning.class, 185, 0xFF8040 ),
		SMS_GSHA_TOTEM( Tpl.RANGED_BONUS, 0.1f, 2, 0, null, 186, 0xC8A060 ),
		SMS_GSHA_CHANT( Tpl.PULSE_DEBUFF, 2, 3, 34, Weakness.class, 187, 0xB080D0 ),
		SMS_GSHA_TWIN( Tpl.DOUBLE, 0.14f, 0.32f, 0, null, 188, 0xFFA060 ),
		SMS_GSHA_WARD( Tpl.BARRIER, 0.09f, 0, 39, null, 189, 0x9060C0 ),
		SMS_WOLF_BITE( Tpl.ON_HIT, 0.2f, 0, 0, Bleeding.class, 190, 0xC8C8D0 ),
		SMS_WOLF_HOWL( Tpl.PULSE_DEBUFF, 2, 2, 34, Terror.class, 191, 0xA0A0B0 ),
		SMS_WOLF_POUNCE( Tpl.DASH, 4, 0.92f, 17, null, 192, 0xB8B8C8 ),
		SMS_WOLF_HUNT( Tpl.MARK, 0.1f, 6, 0, null, 193, 0xE0E0E8 ),
		SMS_WOLF_THROAT( Tpl.EXECUTE, 0.26f, 0.23f, 0, null, 194, 0x9090A0 ),
		SMS_TUR_SHELL( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 195, 0x90B060 ),
		SMS_TUR_SPIKES( Tpl.REFLECT, 0.1f, 0, 0, null, 196, 0xE8DCC0 ),
		SMS_TUR_SNAP( Tpl.ON_HIT, 0.16f, 2, 0, Cripple.class, 197, 0xA0C070 ),
		SMS_TUR_SLOW( Tpl.HEAL_SELF, 0.34f, 0.2f, 46, null, 198, 0x80A050 ),
		SMS_TUR_THORN( Tpl.THORN_AURA, 0.14f, 0, 0, null, 199, 0xC0B080 ),
		SMS_SAP_ROOT( Tpl.ON_HIT, 0.2f, 2, 0, Roots.class, 200, 0x80B060 ),
		SMS_SAP_BARK( Tpl.STAT_DR, 2, 3, 0, null, 201, 0x9A7048 ),
		SMS_SAP_SUN( Tpl.REGEN, 4, 0, 0, null, 202, 0xC0E070 ),
		SMS_SAP_BRANCH( Tpl.CLEAVE, 0.21f, 0, 0, null, 203, 0x70A050 ),
		SMS_SAP_GROVE( Tpl.PULSE_DEBUFF, 2, 2, 34, Roots.class, 204, 0x608840 ),
		SMS_FROG_TONGUE( Tpl.PULL, 3, 0, 14, null, 205, 0xF08090 ),
		SMS_FROG_PAD( Tpl.BARRIER, 0.09f, 0, 37, null, 206, 0x70C070 ),
		SMS_FROG_LEAP( Tpl.DASH, 4, 0.88f, 17, null, 207, 0x90D080 ),
		SMS_FROG_RIPOSTE( Tpl.COUNTER, 0.17f, 0.39f, 0, null, 208, 0xB0E0A0 ),
		SMS_FROG_SLIME( Tpl.ON_HIT, 0.2f, 2, 0, Vertigo.class, 209, 0x60A060 ),
		SMS_COCK_PECK( Tpl.ON_HIT, 0.12f, 1, 0, Paralysis.class, 210, 0xF0D060 ),
		SMS_COCK_GLARE( Tpl.PULSE_DEBUFF, 2, 2, 34, Cripple.class, 211, 0x90D070 ),
		SMS_COCK_TAIL( Tpl.ON_HIT, 0.24f, 0, 0, Poison.class, 212, 0x70A080 ),
		SMS_COCK_CROW( Tpl.TAUNT, 3, 0, 18, null, 213, 0xE04030 ),
		SMS_COCK_WING( Tpl.KNOCK, 0.23f, 0, 8, null, 214, 0xD0A060 ),
		SMS_LIZ_REGEN( Tpl.REGEN, 4, 0, 0, null, 215, 0x60C0A0 ),
		SMS_LIZ_SLASH( Tpl.CLEAVE, 0.21f, 0, 0, null, 216, 0x80D0B0 ),
		SMS_LIZ_TAIL( Tpl.KNOCK, 0.27f, 0, 8, null, 217, 0x50A080 ),
		SMS_LIZ_SCALES( Tpl.STAT_DR, 3, 3, 0, null, 218, 0x408870 ),
		SMS_LIZ_SHED( Tpl.SHED, 0.28f, 0.17f, 46, null, 219, 0xB0E0C0 ),
		SMS_RGOLEM_CRUSH( Tpl.ON_HIT, 0.08f, 1, 0, Paralysis.class, 220, 0xC08060 ),
		SMS_RGOLEM_CRYSTAL( Tpl.REFLECT, 0.08f, 0, 0, null, 221, 0xA088F0 ),
		SMS_RGOLEM_QUAKE( Tpl.PULSE_DAMAGE, 1, 0.53f, 23, Paralysis.class, 222, 0xA06848 ),
		SMS_RGOLEM_ANCHOR( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 223, 0x906050 ),
		SMS_RGOLEM_GUARD( Tpl.TAUNT, 4, 0, 15, null, 224, 0xD09878 ),
		SMS_MAGI_ARC( Tpl.CHAIN, 0.19f, 0.26f, 0, null, 225, 0x80D0FF ),
		SMS_MAGI_LENS( Tpl.RANGED_BONUS, 0.13f, 3, 0, null, 226, 0xA0E8FF ),
		SMS_MAGI_SHIELD( Tpl.BARRIER, 0.1f, 0, 37, null, 227, 0x60A0E0 ),
		SMS_MAGI_OVERLOAD( Tpl.ON_HIT, 0.08f, 1, 0, Paralysis.class, 228, 0xFFF080 ),
		SMS_MAGI_REPAIR( Tpl.HEAL_SELF, 0.3f, 0.21f, 44, null, 229, 0xD8B070 ),
		SMS_ELF_EYE( Tpl.RANGED_BONUS, 0.13f, 3, 0, null, 230, 0xA0E090 ),
		SMS_ELF_VOLLEY( Tpl.BARRAGE, 1.25f, 0, 14, null, 231, 0x80C070 ),
		SMS_ELF_STEP( Tpl.STAT_EVA, 3, 3, 0, null, 232, 0xC0F0B0 ),
		SMS_ELF_PIN( Tpl.ON_HIT, 0.19f, 3, 0, Cripple.class, 233, 0x90B080 ),
		SMS_ELF_SONG( Tpl.HEAL_ALLY, 0.06f, 0, 30, null, 234, 0xE0FFD0 ),
		SMS_ORC_RAGE( Tpl.LOW_HP_DMG, 0.17f, 0, 0, null, 235, 0xE05030 ),
		SMS_ORC_AXE( Tpl.CLEAVE, 0.22f, 0, 0, null, 236, 0xA0B080 ),
		SMS_ORC_ROAR( Tpl.PULSE_DEBUFF, 2, 3, 34, Weakness.class, 237, 0x90A060 ),
		SMS_ORC_THICK( Tpl.STAT_HP, 0.1f, 0, 0, null, 238, 0x80A050 ),
		SMS_ORC_FEAST( Tpl.KILL_HEAL, 0.07f, 0, 0, null, 239, 0xD0B090 ),
		SMS_CEN_GALLOP( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 240, 0xC89060 ),
		SMS_CEN_HOOF( Tpl.KNOCK, 0.27f, 0, 8, null, 241, 0xA07040 ),
		SMS_CEN_LEG( Tpl.ON_HIT, 0.21f, 3, 0, Cripple.class, 242, 0xD0A070 ),
		SMS_CEN_PLAINS( Tpl.RANGED_BONUS, 0.13f, 3, 0, null, 243, 0xE0C080 ),
		SMS_CEN_STAMINA( Tpl.STAT_HP, 0.08f, 0, 0, null, 244, 0xB08050 ),
		SMS_SAL_SCORCH( Tpl.ON_HIT, 0.18f, 0, 0, Burning.class, 245, 0xFF7030 ),
		SMS_SAL_BLAZE( Tpl.PULSE_DAMAGE, 1, 0.45f, 25, Burning.class, 246, 0xF05020 ),
		SMS_SAL_HEAT( Tpl.RANGED_BONUS, 0.1f, 2, 0, null, 247, 0xFFA050 ),
		SMS_SAL_MAGMA( Tpl.STAT_DR, 2, 3, 0, null, 248, 0xC04020 ),
		SMS_SAL_SPIT( Tpl.SPIT, 5, 0.53f, 8, Burning.class, 249, 0xFFC060 ),
		SMS_DELF_SHADOW( Tpl.AMBUSH, 0.21f, 0, 0, null, 250, 0x9080C0 ),
		SMS_DELF_VEIN( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 251, 0xE04060 ),
		SMS_DELF_FADE( Tpl.STEALTH_KILL, 0, 3, 0, null, 252, 0x605080 ),
		SMS_DELF_DANCE( Tpl.STAT_EVA, 3, 3, 0, null, 253, 0xB0A0E0 ),
		SMS_DELF_FINISH( Tpl.EXECUTE, 0.26f, 0.26f, 0, null, 254, 0xD0C0F0 ),
		SMS_MONO_BULWARK( Tpl.DMG_REDUCE, 0.1f, 0, 0, null, 255, 0x8890A8 ),
		SMS_MONO_RUNE( Tpl.THORN_AURA, 0.15f, 0, 0, null, 256, 0x70F0E0 ),
		SMS_MONO_GUARD( Tpl.SHIELD_TAMER, 0.07f, 0, 37, null, 257, 0xA0A8C0 ),
		SMS_MONO_QUAKE( Tpl.PULSE_DAMAGE, 1, 0.56f, 23, Paralysis.class, 258, 0x606880 ),
		SMS_MONO_TAUNT( Tpl.TAUNT, 4, 0, 15, null, 259, 0xC0C8E0 ),
		SMS_MINO_GORE( Tpl.DASH, 4, 0.95f, 17, null, 260, 0xB07040 ),
		SMS_MINO_AXE( Tpl.CLEAVE, 0.25f, 0, 0, null, 261, 0xC8C8D0 ),
		SMS_MINO_RAGE( Tpl.LOW_HP_DMG, 0.17f, 0, 0, null, 262, 0xE04020 ),
		SMS_MINO_STOMP( Tpl.KNOCK, 0.32f, 0, 9, null, 263, 0x906040 ),
		SMS_MINO_FEAST( Tpl.KILL_FRENZY, 0.06f, 10, 0, null, 264, 0xD09060 ),
		SMS_HARP_TALON( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 265, 0xE0A060 ),
		SMS_HARP_DIVE( Tpl.DASH, 5, 0.88f, 16, null, 266, 0xC09060 ),
		SMS_HARP_SHRIEK( Tpl.PULSE_DEBUFF, 2, 2, 31, Vertigo.class, 267, 0xD080C0 ),
		SMS_HARP_GUST( Tpl.KNOCK, 0.23f, 0, 7, null, 268, 0xE0D0B0 ),
		SMS_HARP_SKY( Tpl.STAT_EVA, 3, 3, 0, null, 269, 0xF0E0C0 ),
		SMS_SIR_LULL( Tpl.ON_HIT, 0.16f, 2, 0, Vertigo.class, 270, 0xD090F0 ),
		SMS_SIR_CHARM( Tpl.PULSE_DEBUFF, 2, 2, 36, Charm.class, 271, 0xFF80C0 ),
		SMS_SIR_ECHO( Tpl.DOUBLE, 0.14f, 0.32f, 0, null, 272, 0xB070E0 ),
		SMS_SIR_TIDE( Tpl.BARRIER, 0.09f, 0, 37, null, 273, 0x70C0E0 ),
		SMS_SIR_HIGH( Tpl.RANGED_BONUS, 0.1f, 2, 0, null, 274, 0xF0C0FF ),
		SMS_MER_HEAL( Tpl.HEAL_ALLY, 0.09f, 0, 28, null, 275, 0x80E0D0 ),
		SMS_MER_BUBBLE( Tpl.SHIELD_TAMER, 0.07f, 0, 34, null, 276, 0xA0E0FF ),
		SMS_MER_WAVE( Tpl.KNOCK, 0.23f, 0, 8, null, 277, 0x50B0C0 ),
		SMS_MER_PEARL( Tpl.REGEN, 4, 0, 0, null, 278, 0xF0F0FF ),
		SMS_MER_CHILL( Tpl.PULSE_DEBUFF, 2, 2, 31, Chill.class, 279, 0x60A0E0 ),
		SMS_GRIF_DIVE( Tpl.DASH, 5, 0.95f, 17, null, 280, 0xE0C080 ),
		SMS_GRIF_TALON( Tpl.HIT_EXTRA, 0.26f, 0.26f, 0, null, 281, 0xC09050 ),
		SMS_GRIF_SCREECH( Tpl.PULSE_DEBUFF, 2, 2, 31, Paralysis.class, 282, 0xF0F0E0 ),
		SMS_GRIF_WINGS( Tpl.STAT_EVA, 3, 3, 0, null, 283, 0xA07040 ),
		SMS_GRIF_PRIDE( Tpl.BONUS_VS, 0.14f, 0, 0, Paralysis.class, 284, 0xFFD060 ),
		SMS_UNI_HORN( Tpl.HEAL_ALLY, 0.09f, 0, 28, null, 285, 0xFFE0A0 ),
		SMS_UNI_PURE( Tpl.SHIELD_TAMER, 0.07f, 0, 34, null, 286, 0xF0F0FF ),
		SMS_UNI_RAINBOW( Tpl.PULSE_DEBUFF, 2, 2, 34, Blindness.class, 287, 0xF0A0E0 ),
		SMS_UNI_CHARGE( Tpl.DASH, 4, 0.92f, 17, null, 288, 0xE0E0F0 ),
		SMS_UNI_GRACE( Tpl.REGEN, 4, 0, 0, null, 289, 0xC0F0C0 ),
		SMS_DUL_DREAD( Tpl.ON_HIT, 0.12f, 3, 0, Terror.class, 290, 0x80F0C0 ),
		SMS_DUL_SOUL( Tpl.HIT_HEAL, 0.07f, 0, 0, null, 291, 0x60E0A0 ),
		SMS_DUL_UNDYING( Tpl.LAST_STAND, 0, 2, 0, null, 292, 0x707890 ),
		SMS_DUL_WAIL( Tpl.PULSE_DEBUFF, 2, 2, 36, Terror.class, 293, 0xC0D0E0 ),
		SMS_DUL_EXECUTE( Tpl.EXECUTE, 0.26f, 0.3f, 0, null, 294, 0xA0B0C0 ),
		SMS_AST_FLASH( Tpl.DOUBLE, 0.16f, 0.38f, 0, null, 295, 0xE8F4FF ),
		SMS_AST_CLEAVE( Tpl.CLEAVE, 0.28f, 0, 0, null, 296, 0xC0D8FF ),
		SMS_AST_PARRY( Tpl.COUNTER, 0.2f, 0.45f, 0, null, 297, 0x90B0F0 ),
		SMS_AST_FOCUS( Tpl.STAT_ACC, 3, 2, 0, null, 298, 0xFFFFFF ),
		SMS_AST_FINISH( Tpl.EXECUTE, 0.3f, 0.3f, 0, null, 299, 0xF0E0A0 ),
		SMS_LUN_STAR( Tpl.RANGED_BONUS, 0.14f, 2, 0, null, 300, 0xFFF0A0 ),
		SMS_LUN_METEOR( Tpl.PULSE_DAMAGE, 1, 0.6f, 25, Blindness.class, 301, 0xB090FF ),
		SMS_LUN_TWIN( Tpl.DOUBLE, 0.16f, 0.34f, 0, null, 302, 0xD0C0FF ),
		SMS_LUN_VEIL( Tpl.BARRIER, 0.11f, 0, 34, null, 303, 0x8060C0 ),
		SMS_LUN_CURSE( Tpl.ON_HIT, 0.2f, 4, 0, Hex.class, 304, 0xA070E0 ),
		SMS_ELY_PRAYER( Tpl.HEAL_ALLY, 0.1f, 0, 25, null, 305, 0xFFF0C0 ),
		SMS_ELY_SANCT( Tpl.SHIELD_TAMER, 0.09f, 0, 32, null, 306, 0xFFE8A0 ),
		SMS_ELY_LIGHT( Tpl.PULSE_DEBUFF, 2, 2, 31, Blindness.class, 307, 0xFFFFE0 ),
		SMS_ELY_GRACE( Tpl.REGEN, 3, 0, 0, null, 308, 0xF0FFD0 ),
		SMS_ELY_SMITE( Tpl.BONUS_VS, 0.17f, 0, 0, Blindness.class, 309, 0xE8C060 ),
		SMS_GAR_SLAY( Tpl.BONUS_VS, 0.14f, 0, 0, Vulnerable.class, 310, 0xE04030 ),
		SMS_GAR_GREAT( Tpl.CLEAVE, 0.28f, 0, 0, null, 311, 0xD0D8E8 ),
		SMS_GAR_SCAR( Tpl.LOW_HP_DMG, 0.17f, 0, 0, null, 312, 0xC04030 ),
		SMS_GAR_ARMOR( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 313, 0x909AB0 ),
		SMS_GAR_BREAK( Tpl.ON_HIT, 0.24f, 3, 0, Vulnerable.class, 314, 0xFF8050 ),
		SMS_SIL_GALE( Tpl.BARRAGE, 1.28f, 0, 12, null, 315, 0x80F0E0 ),
		SMS_SIL_WIND( Tpl.RANGED_BONUS, 0.14f, 3, 0, null, 316, 0xC0FFF0 ),
		SMS_SIL_STEP( Tpl.STAT_EVA, 4, 3, 0, null, 317, 0xE0FFF8 ),
		SMS_SIL_BOLT( Tpl.CHAIN, 0.2f, 0.3f, 0, null, 318, 0xA0E0FF ),
		SMS_SIL_PIN( Tpl.ON_HIT, 0.2f, 2, 0, Roots.class, 319, 0x60C0B0 ),
		SMS_BAR_WALL( Tpl.TAUNT, 5, 0, 14, null, 320, 0x7090D0 ),
		SMS_BAR_GUARD( Tpl.SHIELD_TAMER, 0.09f, 0, 32, null, 321, 0xF0D070 ),
		SMS_BAR_BASH( Tpl.KNOCK, 0.32f, 0, 8, null, 322, 0xA0B0D0 ),
		SMS_BAR_HOLD( Tpl.DMG_REDUCE, 0.1f, 0, 0, null, 323, 0xC0C8E0 ),
		SMS_BAR_SPIKE( Tpl.REFLECT, 0.13f, 0, 0, null, 324, 0xE0E8F0 ),
		SMS_KAEL_TWIN( Tpl.DOUBLE, 0.16f, 0.34f, 0, null, 325, 0xB080F0 ),
		SMS_KAEL_VEIN( Tpl.ON_HIT, 0.26f, 0, 0, Bleeding.class, 326, 0xE03050 ),
		SMS_KAEL_SHADOW( Tpl.AMBUSH, 0.25f, 0, 0, null, 327, 0x6050A0 ),
		SMS_KAEL_VANISH( Tpl.STEALTH_KILL, 0, 4, 0, null, 328, 0x404070 ),
		SMS_KAEL_MARK( Tpl.MARK, 0.14f, 6, 0, null, 329, 0xD060F0 ),
		SMS_FRE_ICE( Tpl.ON_HIT, 0.28f, 3, 0, Chill.class, 330, 0xC0F0FF ),
		SMS_FRE_BLIZZ( Tpl.PULSE_DAMAGE, 1, 0.56f, 25, Chill.class, 331, 0x90D8FF ),
		SMS_FRE_CROWN( Tpl.BARRIER, 0.11f, 0, 34, null, 332, 0xE0F8FF ),
		SMS_FRE_SHARD( Tpl.BONUS_VS, 0.15f, 0, 0, Chill.class, 333, 0xA0E0FF ),
		SMS_FRE_FROST( Tpl.PULSE_DEBUFF, 2, 2, 34, Roots.class, 334, 0x70B0E0 ),
		SMS_SLIME_HEAP_1( Tpl.KNOCK, 0.24f, 0, 8, null, 335, 0x7CD060 ),
		SMS_SLIME_HEAP_2( Tpl.DMG_REDUCE, 0.07f, 0, 0, null, 336, 0x6DB754 ),
		SMS_SLIME_HEAP_3( Tpl.HIT_EXTRA, 0.23f, 0.23f, 0, null, 337, 0xA0DD8C ),
		SMS_SLIME_HEAP_4( Tpl.STAT_HP, 0.09f, 0, 0, null, 338, 0x60A24A ),
		SMS_SLIME_HEAP_5( Tpl.HEAL_SELF, 0.28f, 0.19f, 44, null, 339, 0xBDE7AF ),
		SMS_HELM_SLIME_1( Tpl.TAUNT, 4, 0, 15, null, 340, 0x90C880 ),
		SMS_HELM_SLIME_2( Tpl.STAT_DR, 3, 3, 0, null, 341, 0x7EB070 ),
		SMS_HELM_SLIME_3( Tpl.COUNTER, 0.18f, 0.38f, 0, null, 342, 0xAFD7A3 ),
		SMS_HELM_SLIME_4( Tpl.BARRIER, 0.1f, 0, 37, null, 343, 0x709C63 ),
		SMS_HELM_SLIME_5( Tpl.DASH, 4, 0.92f, 16, null, 344, 0xC7E3BF ),
		SMS_SLIME_KING_1( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 345, 0x58D860 ),
		SMS_SLIME_KING_2( Tpl.DEVOUR, 1, 2, 0, null, 346, 0x4DBE54 ),
		SMS_SLIME_KING_3( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Cripple.class, 347, 0x86E28C ),
		SMS_SLIME_KING_4( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 348, 0x44A84A ),
		SMS_SLIME_KING_5( Tpl.STEAL, 0.16f, 0, 0, null, 349, 0xABEBAF ),
		SMS_FROST_SLIME_1( Tpl.ON_HIT, 0.22f, 3, 0, Chill.class, 350, 0x7CC4FF ),
		SMS_FROST_SLIME_2( Tpl.PULSE_DEBUFF, 2, 2, 32, Chill.class, 351, 0x6DACE0 ),
		SMS_FROST_SLIME_3( Tpl.STAT_DR, 3, 3, 0, null, 352, 0xA0D4FF ),
		SMS_FROST_SLIME_4( Tpl.SPIT, 5, 0.46f, 8, Chill.class, 353, 0x6098C6 ),
		SMS_FROST_SLIME_5( Tpl.BONUS_VS, 0.13f, 0, 0, Chill.class, 354, 0xBDE1FF ),
		SMS_CRYSTAL_SLIME_1( Tpl.REFLECT, 0.08f, 0, 0, null, 355, 0x90D8FF ),
		SMS_CRYSTAL_SLIME_2( Tpl.ON_HIT, 0.24f, 3, 0, Chill.class, 356, 0x7EBEE0 ),
		SMS_CRYSTAL_SLIME_3( Tpl.PULSE_DAMAGE, 1, 0.51f, 24, Chill.class, 357, 0xAFE2FF ),
		SMS_CRYSTAL_SLIME_4( Tpl.BARRIER, 0.1f, 0, 37, null, 358, 0x70A8C6 ),
		SMS_CRYSTAL_SLIME_5( Tpl.ON_HIT, 0.16f, 2, 0, Roots.class, 359, 0xC7EBFF ),
		SMS_GLACIER_SLIME_1( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Chill.class, 360, 0xA8E0FF ),
		SMS_GLACIER_SLIME_2( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 361, 0x93C5E0 ),
		SMS_GLACIER_SLIME_3( Tpl.PULSE_DEBUFF, 2, 2, 36, Roots.class, 362, 0xC0E8FF ),
		SMS_GLACIER_SLIME_4( Tpl.THORN_AURA, 0.15f, 0, 0, null, 363, 0x83AEC6 ),
		SMS_GLACIER_SLIME_5( Tpl.BONUS_VS, 0.15f, 0, 0, Chill.class, 364, 0xD3EFFF ),
		SMS_FLAME_SLIME_1( Tpl.ON_HIT, 0.15f, 0, 0, Burning.class, 365, 0xFF7840 ),
		SMS_FLAME_SLIME_2( Tpl.LOW_HP_DMG, 0.15f, 0, 0, null, 366, 0xE06938 ),
		SMS_FLAME_SLIME_3( Tpl.SPIT, 5, 0.46f, 8, Burning.class, 367, 0xFF9D75 ),
		SMS_FLAME_SLIME_4( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 368, 0xC65D31 ),
		SMS_FLAME_SLIME_5( Tpl.FAINT_BURST, 0.76f, 0, 0, null, 369, 0xFFBB9F ),
		SMS_LAVA_SLIME_1( Tpl.STAT_DR, 3, 3, 0, null, 370, 0xF06028 ),
		SMS_LAVA_SLIME_2( Tpl.ON_HIT, 0.17f, 0, 0, Burning.class, 371, 0xD35423 ),
		SMS_LAVA_SLIME_3( Tpl.THORN_AURA, 0.14f, 0, 0, null, 372, 0xF48C64 ),
		SMS_LAVA_SLIME_4( Tpl.PULSE_DAMAGE, 1, 0.51f, 24, Burning.class, 373, 0xBB4A1F ),
		SMS_LAVA_SLIME_5( Tpl.HEAL_SELF, 0.3f, 0.21f, 44, null, 374, 0xF7AF93 ),
		SMS_VOLCANO_SLIME_1( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Burning.class, 375, 0xFF5020 ),
		SMS_VOLCANO_SLIME_2( Tpl.SPIT, 5, 0.53f, 8, Burning.class, 376, 0xE0461C ),
		SMS_VOLCANO_SLIME_3( Tpl.LOW_HP_DMG, 0.17f, 0, 0, null, 377, 0xFF815E ),
		SMS_VOLCANO_SLIME_4( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 378, 0xC63E18 ),
		SMS_VOLCANO_SLIME_5( Tpl.FAINT_BURST, 0.87f, 0, 0, null, 379, 0xFFA78F ),
		SMS_SHADOW_SLIME_1( Tpl.ON_HIT, 0.21f, 3, 0, Weakness.class, 380, 0x8068B0 ),
		SMS_SHADOW_SLIME_2( Tpl.STEALTH_KILL, 0, 3, 0, null, 381, 0x705B9A ),
		SMS_SHADOW_SLIME_3( Tpl.AMBUSH, 0.19f, 0, 0, null, 382, 0xA392C6 ),
		SMS_SHADOW_SLIME_4( Tpl.PULSE_DEBUFF, 2, 2, 32, Blindness.class, 383, 0x635189 ),
		SMS_SHADOW_SLIME_5( Tpl.STAT_EVA, 3, 3, 0, null, 384, 0xBFB3D7 ),
		SMS_VOID_SLIME_1( Tpl.ON_HIT, 0.18f, 4, 0, Hex.class, 385, 0xA070F0 ),
		SMS_VOID_SLIME_2( Tpl.HIT_HEAL, 0.06f, 0, 0, null, 386, 0x8C62D3 ),
		SMS_VOID_SLIME_3( Tpl.HIT_EXTRA, 0.26f, 0.25f, 0, null, 387, 0xBA98F4 ),
		SMS_VOID_SLIME_4( Tpl.PULSE_DEBUFF, 2, 2, 32, Weakness.class, 388, 0x7C57BB ),
		SMS_VOID_SLIME_5( Tpl.BARRIER, 0.1f, 0, 37, null, 389, 0xCFB7F7 ),
		SMS_ABYSS_SLIME_1( Tpl.DEVOUR, 1, 2, 0, null, 390, 0xB050E0 ),
		SMS_ABYSS_SLIME_2( Tpl.PULSE_DEBUFF, 2, 2, 36, Terror.class, 391, 0x9A46C5 ),
		SMS_ABYSS_SLIME_3( Tpl.HIT_HEAL, 0.07f, 0, 0, null, 392, 0xC681E8 ),
		SMS_ABYSS_SLIME_4( Tpl.CLEAVE, 0.24f, 0, 0, null, 393, 0x893EAE ),
		SMS_ABYSS_SLIME_5( Tpl.EXECUTE, 0.27f, 0.28f, 0, null, 394, 0xD7A7EF ),
		SMS_GOBLIN_WARLOCK_1( Tpl.ON_HIT, 0.17f, 0, 0, Burning.class, 395, 0x80D860 ),
		SMS_GOBLIN_WARLOCK_2( Tpl.ON_HIT, 0.18f, 4, 0, Hex.class, 396, 0x70BE54 ),
		SMS_GOBLIN_WARLOCK_3( Tpl.RANGED_BONUS, 0.12f, 2, 0, null, 397, 0xA3E28C ),
		SMS_GOBLIN_WARLOCK_4( Tpl.PULSE_DEBUFF, 2, 2, 32, Weakness.class, 398, 0x63A84A ),
		SMS_GOBLIN_WARLOCK_5( Tpl.HEAL_ALLY, 0.08f, 0, 28, null, 399, 0xBFEBAF ),
		SMS_GOBLIN_KING_1( Tpl.RANGED_BONUS, 0.13f, 2, 0, null, 400, 0xF0C040 ),
		SMS_GOBLIN_KING_2( Tpl.BARRAGE, 1.23f, 0, 14, null, 401, 0xD3A838 ),
		SMS_GOBLIN_KING_3( Tpl.PULSE_DEBUFF, 2, 2, 36, Terror.class, 402, 0xF4D175 ),
		SMS_GOBLIN_KING_4( Tpl.STEAL, 0.16f, 0, 0, null, 403, 0xBB9531 ),
		SMS_GOBLIN_KING_5( Tpl.KNOCK, 0.28f, 0, 8, null, 404, 0xF7DF9F ),
		SMS_ROCK_SPIRIT_1( Tpl.ON_HIT, 0.07f, 1, 0, Paralysis.class, 405, 0xC09A68 ),
		SMS_ROCK_SPIRIT_2( Tpl.STAT_DR, 3, 3, 0, null, 406, 0xA8875B ),
		SMS_ROCK_SPIRIT_3( Tpl.SPIT, 5, 0.46f, 8, null, 407, 0xD1B692 ),
		SMS_ROCK_SPIRIT_4( Tpl.SHIELD_TAMER, 0.07f, 0, 36, null, 408, 0x957851 ),
		SMS_ROCK_SPIRIT_5( Tpl.PULSE_DAMAGE, 1, 0.47f, 24, Cripple.class, 409, 0xDFCCB3 ),
		SMS_EARTH_SPIRIT_1( Tpl.KNOCK, 0.26f, 0, 8, null, 410, 0xD8A050 ),
		SMS_EARTH_SPIRIT_2( Tpl.BARRIER, 0.1f, 0, 37, null, 411, 0xBE8C46 ),
		SMS_EARTH_SPIRIT_3( Tpl.PULSE_DEBUFF, 2, 2, 36, Roots.class, 412, 0xE2BA81 ),
		SMS_EARTH_SPIRIT_4( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 413, 0xA87C3E ),
		SMS_EARTH_SPIRIT_5( Tpl.REGEN, 4, 0, 0, null, 414, 0xEBCFA7 ),
		SMS_EARTH_LORD_1( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Paralysis.class, 415, 0xFFB840 ),
		SMS_EARTH_LORD_2( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 416, 0xE0A138 ),
		SMS_EARTH_LORD_3( Tpl.CLEAVE, 0.24f, 0, 0, null, 417, 0xFFCB75 ),
		SMS_EARTH_LORD_4( Tpl.THORN_AURA, 0.15f, 0, 0, null, 418, 0xC68F31 ),
		SMS_EARTH_LORD_5( Tpl.LAST_STAND, 0, 2, 0, null, 419, 0xFFDB9F ),
		SMS_FLOWER_FAIRY_1( Tpl.HEAL_ALLY, 0.08f, 0, 28, null, 420, 0xFF90C0 ),
		SMS_FLOWER_FAIRY_2( Tpl.PULSE_DEBUFF, 2, 2, 32, Vertigo.class, 421, 0xE07EA8 ),
		SMS_FLOWER_FAIRY_3( Tpl.STAT_EVA, 3, 3, 0, null, 422, 0xFFAFD1 ),
		SMS_FLOWER_FAIRY_4( Tpl.SHIELD_TAMER, 0.07f, 0, 36, null, 423, 0xC67095 ),
		SMS_FLOWER_FAIRY_5( Tpl.ON_HIT, 0.15f, 2, 0, Roots.class, 424, 0xFFC7DF ),
		SMS_FAIRY_PRINCESS_1( Tpl.HEAL_ALLY, 0.08f, 0, 28, null, 425, 0xC0A8FF ),
		SMS_FAIRY_PRINCESS_2( Tpl.SHIELD_TAMER, 0.07f, 0, 36, null, 426, 0xA893E0 ),
		SMS_FAIRY_PRINCESS_3( Tpl.ON_HIT, 0.2f, 2, 0, Blindness.class, 427, 0xD1C0FF ),
		SMS_FAIRY_PRINCESS_4( Tpl.RANGED_BONUS, 0.12f, 2, 0, null, 428, 0x9583C6 ),
		SMS_FAIRY_PRINCESS_5( Tpl.REGEN, 4, 0, 0, null, 429, 0xDFD3FF ),
		SMS_FAIRY_QUEEN_1( Tpl.HEAL_ALLY, 0.09f, 0, 28, null, 430, 0xFF9CE0 ),
		SMS_FAIRY_QUEEN_2( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 431, 0xE089C5 ),
		SMS_FAIRY_QUEEN_3( Tpl.PULSE_DEBUFF, 2, 2, 36, Charm.class, 432, 0xFFB7E8 ),
		SMS_FAIRY_QUEEN_4( Tpl.BARRIER, 0.11f, 0, 37, null, 433, 0xC679AE ),
		SMS_FAIRY_QUEEN_5( Tpl.DOUBLE, 0.14f, 0.33f, 0, null, 434, 0xFFCDEF ),
		SMS_THUNDER_RABBIT_1( Tpl.ON_HIT, 0.07f, 1, 0, Paralysis.class, 435, 0xFFE050 ),
		SMS_THUNDER_RABBIT_2( Tpl.DASH, 4, 0.84f, 16, null, 436, 0xE0C546 ),
		SMS_THUNDER_RABBIT_3( Tpl.STAT_EVA, 3, 3, 0, null, 437, 0xFFE881 ),
		SMS_THUNDER_RABBIT_4( Tpl.CHAIN, 0.18f, 0.24f, 0, null, 438, 0xC6AE3E ),
		SMS_THUNDER_RABBIT_5( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 439, 0xFFEFA7 ),
		SMS_WAR_RABBIT_1( Tpl.DASH, 4, 0.92f, 16, null, 440, 0xE8C8A0 ),
		SMS_WAR_RABBIT_2( Tpl.DOUBLE, 0.14f, 0.32f, 0, null, 441, 0xCCB08C ),
		SMS_WAR_RABBIT_3( Tpl.COUNTER, 0.18f, 0.38f, 0, null, 442, 0xEED7BA ),
		SMS_WAR_RABBIT_4( Tpl.STAT_DR, 3, 3, 0, null, 443, 0xB49C7C ),
		SMS_WAR_RABBIT_5( Tpl.KILL_FRENZY, 0.06f, 9, 0, null, 444, 0xF3E3CF ),
		SMS_MOON_RABBIT_1( Tpl.DASH, 4, 0.97f, 16, null, 445, 0xB8A8FF ),
		SMS_MOON_RABBIT_2( Tpl.DOUBLE, 0.14f, 0.33f, 0, null, 446, 0xA193E0 ),
		SMS_MOON_RABBIT_3( Tpl.STAT_EVA, 3, 3, 0, null, 447, 0xCBC0FF ),
		SMS_MOON_RABBIT_4( Tpl.ON_HIT, 0.21f, 2, 0, Blindness.class, 448, 0x8F83C6 ),
		SMS_MOON_RABBIT_5( Tpl.STEALTH_KILL, 0, 3, 0, null, 449, 0xDBD3FF ),
		SMS_MUSH_BRAWLER_1( Tpl.ON_HIT, 0.22f, 0, 0, Poison.class, 450, 0xE87848 ),
		SMS_MUSH_BRAWLER_2( Tpl.DOUBLE, 0.12f, 0.29f, 0, null, 451, 0xCC693F ),
		SMS_MUSH_BRAWLER_3( Tpl.COUNTER, 0.16f, 0.34f, 0, null, 452, 0xEE9D7B ),
		SMS_MUSH_BRAWLER_4( Tpl.STAT_HP, 0.09f, 0, 0, null, 453, 0xB45D38 ),
		SMS_MUSH_BRAWLER_5( Tpl.PULSE_DEBUFF, 2, 2, 32, Poison.class, 454, 0xF3BBA3 ),
		SMS_MUSH_KNIGHT_1( Tpl.ON_HIT, 0.24f, 0, 0, Poison.class, 455, 0xB070D8 ),
		SMS_MUSH_KNIGHT_2( Tpl.TAUNT, 4, 0, 15, null, 456, 0x9A62BE ),
		SMS_MUSH_KNIGHT_3( Tpl.STAT_DR, 3, 3, 0, null, 457, 0xC698E2 ),
		SMS_MUSH_KNIGHT_4( Tpl.BONUS_VS, 0.14f, 0, 0, Poison.class, 458, 0x8957A8 ),
		SMS_MUSH_KNIGHT_5( Tpl.BARRIER, 0.1f, 0, 37, null, 459, 0xD7B7EB ),
		SMS_MUSH_LORD_1( Tpl.PULSE_DEBUFF, 2, 2, 32, Poison.class, 460, 0xE078C0 ),
		SMS_MUSH_LORD_2( Tpl.REGEN, 4, 0, 0, null, 461, 0xC569A8 ),
		SMS_MUSH_LORD_3( Tpl.ON_HIT, 0.17f, 2, 0, Roots.class, 462, 0xE89DD1 ),
		SMS_MUSH_LORD_4( Tpl.THORN_AURA, 0.15f, 0, 0, null, 463, 0xAE5D95 ),
		SMS_MUSH_LORD_5( Tpl.HEAL_ALLY, 0.09f, 0, 28, null, 464, 0xEFBBDF ),
		SMS_LANTERN_FLY_1( Tpl.ON_HIT, 0.18f, 2, 0, Blindness.class, 465, 0xFFD050 ),
		SMS_LANTERN_FLY_2( Tpl.RANGED_BONUS, 0.11f, 2, 0, null, 466, 0xE0B746 ),
		SMS_LANTERN_FLY_3( Tpl.STAT_EVA, 3, 3, 0, null, 467, 0xFFDD81 ),
		SMS_LANTERN_FLY_4( Tpl.HEAL_ALLY, 0.08f, 0, 28, null, 468, 0xC6A23E ),
		SMS_LANTERN_FLY_5( Tpl.SPIT, 5, 0.46f, 8, null, 469, 0xFFE7A7 ),
		SMS_STAR_FLY_1( Tpl.RANGED_BONUS, 0.12f, 2, 0, null, 470, 0x90B0FF ),
		SMS_STAR_FLY_2( Tpl.BARRAGE, 1.23f, 0, 14, null, 471, 0x7E9AE0 ),
		SMS_STAR_FLY_3( Tpl.ON_HIT, 0.2f, 2, 0, Blindness.class, 472, 0xAFC6FF ),
		SMS_STAR_FLY_4( Tpl.BARRIER, 0.1f, 0, 37, null, 473, 0x7089C6 ),
		SMS_STAR_FLY_5( Tpl.STAT_EVA, 3, 3, 0, null, 474, 0xC7D7FF ),
		SMS_AURORA_FLY_1( Tpl.BARRAGE, 1.23f, 0, 14, null, 475, 0x70F0C0 ),
		SMS_AURORA_FLY_2( Tpl.PULSE_DEBUFF, 2, 2, 32, Blindness.class, 476, 0x62D3A8 ),
		SMS_AURORA_FLY_3( Tpl.CHAIN, 0.2f, 0.28f, 0, null, 477, 0x98F4D1 ),
		SMS_AURORA_FLY_4( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 478, 0x57BB95 ),
		SMS_AURORA_FLY_5( Tpl.RANGED_BONUS, 0.13f, 2, 0, null, 479, 0xB7F7DF ),
		SMS_KOBOLD_CAPTAIN_1( Tpl.CLEAVE, 0.23f, 0, 0, null, 480, 0x6090D8 ),
		SMS_KOBOLD_CAPTAIN_2( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 481, 0x547EBE ),
		SMS_KOBOLD_CAPTAIN_3( Tpl.SHIELD_TAMER, 0.07f, 0, 36, null, 482, 0x8CAFE2 ),
		SMS_KOBOLD_CAPTAIN_4( Tpl.KILL_FRENZY, 0.06f, 9, 0, null, 483, 0x4A70A8 ),
		SMS_KOBOLD_CAPTAIN_5( Tpl.BONUS_VS, 0.14f, 0, 0, Bleeding.class, 484, 0xAFC7EB ),
		SMS_DRAGON_KOBOLD_1( Tpl.SPIT, 5, 0.53f, 8, Burning.class, 485, 0xF06038 ),
		SMS_DRAGON_KOBOLD_2( Tpl.ON_HIT, 0.24f, 0, 0, Bleeding.class, 486, 0xD35431 ),
		SMS_DRAGON_KOBOLD_3( Tpl.STAT_DR, 3, 3, 0, null, 487, 0xF48C6F ),
		SMS_DRAGON_KOBOLD_4( Tpl.DASH, 4, 0.97f, 16, null, 488, 0xBB4A2B ),
		SMS_DRAGON_KOBOLD_5( Tpl.LOW_HP_DMG, 0.17f, 0, 0, null, 489, 0xF7AF9B ),
		SMS_SILVER_WOLF_1( Tpl.ON_HIT, 0.22f, 0, 0, Bleeding.class, 490, 0xC0D0F0 ),
		SMS_SILVER_WOLF_2( Tpl.PULSE_DEBUFF, 2, 2, 36, Terror.class, 491, 0xA8B7D3 ),
		SMS_SILVER_WOLF_3( Tpl.DASH, 4, 0.92f, 16, null, 492, 0xD1DDF4 ),
		SMS_SILVER_WOLF_4( Tpl.BONUS_VS, 0.14f, 0, 0, Bleeding.class, 493, 0x95A2BB ),
		SMS_SILVER_WOLF_5( Tpl.HASTE_ON_HIT, 0, 3, 12, null, 494, 0xDFE7F7 ),
		SMS_FENRIR_1( Tpl.ON_HIT, 0.24f, 0, 0, Bleeding.class, 495, 0x80D8FF ),
		SMS_FENRIR_2( Tpl.PULSE_DEBUFF, 2, 2, 36, Terror.class, 496, 0x70BEE0 ),
		SMS_FENRIR_3( Tpl.EXECUTE, 0.27f, 0.28f, 0, null, 497, 0xA3E2FF ),
		SMS_FENRIR_4( Tpl.ON_HIT, 0.25f, 3, 0, Chill.class, 498, 0x63A8C6 ),
		SMS_FENRIR_5( Tpl.LAST_STAND, 0, 2, 0, null, 499, 0xBFEBFF ),
		SMS_IRON_TURTLE_1( Tpl.REFLECT, 0.08f, 0, 0, null, 500, 0xA0A8C0 ),
		SMS_IRON_TURTLE_2( Tpl.TAUNT, 4, 0, 15, null, 501, 0x8C93A8 ),
		SMS_IRON_TURTLE_3( Tpl.STAT_DR, 3, 3, 0, null, 502, 0xBAC0D1 ),
		SMS_IRON_TURTLE_4( Tpl.KNOCK, 0.26f, 0, 8, null, 503, 0x7C8395 ),
		SMS_IRON_TURTLE_5( Tpl.BARRIER, 0.1f, 0, 37, null, 504, 0xCFD3DF ),
		SMS_MOUNTAIN_TURTLE_1( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 505, 0x90B870 ),
		SMS_MOUNTAIN_TURTLE_2( Tpl.THORN_AURA, 0.15f, 0, 0, null, 506, 0x7EA162 ),
		SMS_MOUNTAIN_TURTLE_3( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 507, 0xAFCB98 ),
		SMS_MOUNTAIN_TURTLE_4( Tpl.REGEN, 4, 0, 0, null, 508, 0x708F57 ),
		SMS_MOUNTAIN_TURTLE_5( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Cripple.class, 509, 0xC7DBB7 ),
		SMS_TREANT_1( Tpl.ON_HIT, 0.16f, 2, 0, Roots.class, 510, 0x80B858 ),
		SMS_TREANT_2( Tpl.REGEN, 4, 0, 0, null, 511, 0x70A14D ),
		SMS_TREANT_3( Tpl.TAUNT, 4, 0, 15, null, 512, 0xA3CB86 ),
		SMS_TREANT_4( Tpl.CLEAVE, 0.23f, 0, 0, null, 513, 0x638F44 ),
		SMS_TREANT_5( Tpl.STAT_HP, 0.1f, 0, 0, null, 514, 0xBFDBAB ),
		SMS_ELDER_TREANT_1( Tpl.PULSE_DEBUFF, 2, 2, 36, Roots.class, 515, 0x70A048 ),
		SMS_ELDER_TREANT_2( Tpl.HEAL_ALLY, 0.09f, 0, 28, null, 516, 0x628C3F ),
		SMS_ELDER_TREANT_3( Tpl.DMG_REDUCE, 0.08f, 0, 0, null, 517, 0x98BA7B ),
		SMS_ELDER_TREANT_4( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Roots.class, 518, 0x577C38 ),
		SMS_ELDER_TREANT_5( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 519, 0xB7CFA3 ),
		SMS_FROG_COMMANDER_1( Tpl.DOUBLE, 0.14f, 0.32f, 0, null, 520, 0x60C868 ),
		SMS_FROG_COMMANDER_2( Tpl.DASH, 4, 0.92f, 16, null, 521, 0x54B05B ),
		SMS_FROG_COMMANDER_3( Tpl.COUNTER, 0.18f, 0.38f, 0, null, 522, 0x8CD792 ),
		SMS_FROG_COMMANDER_4( Tpl.SHIELD_TAMER, 0.07f, 0, 36, null, 523, 0x4A9C51 ),
		SMS_FROG_COMMANDER_5( Tpl.STAT_ACC, 3, 2, 0, null, 524, 0xAFE3B3 ),
		SMS_FROG_KING_1( Tpl.HIT_EXTRA, 0.27f, 0.26f, 0, null, 525, 0x58D060 ),
		SMS_FROG_KING_2( Tpl.PULSE_DEBUFF, 2, 2, 32, Vertigo.class, 526, 0x4DB754 ),
		SMS_FROG_KING_3( Tpl.PULSE_DAMAGE, 1, 0.54f, 24, Cripple.class, 527, 0x86DD8C ),
		SMS_FROG_KING_4( Tpl.SHIELD_TAMER, 0.08f, 0, 36, null, 528, 0x44A24A ),
		SMS_FROG_KING_5( Tpl.DOUBLE, 0.14f, 0.33f, 0, null, 529, 0xABE7AF ),
		SMS_VENOM_COCKATRICE_1( Tpl.ON_HIT, 0.24f, 0, 0, Poison.class, 530, 0xB070D0 ),
		SMS_VENOM_COCKATRICE_2( Tpl.SPIT, 5, 0.49f, 8, Poison.class, 531, 0x9A62B7 ),
		SMS_VENOM_COCKATRICE_3( Tpl.PULSE_DEBUFF, 2, 2, 32, Weakness.class, 532, 0xC698DD ),
		SMS_VENOM_COCKATRICE_4( Tpl.STAT_EVA, 3, 3, 0, null, 533, 0x8957A2 ),
		SMS_VENOM_COCKATRICE_5( Tpl.BONUS_VS, 0.14f, 0, 0, Poison.class, 534, 0xD7B7E7 ),
		SMS_BASILISK_1( Tpl.ON_HIT, 0.09f, 1, 0, Paralysis.class, 535, 0xC060E0 ),
		SMS_BASILISK_2( Tpl.PULSE_DEBUFF, 2, 2, 36, Paralysis.class, 536, 0xA854C5 ),
		SMS_BASILISK_3( Tpl.ON_HIT, 0.25f, 0, 0, Poison.class, 537, 0xD18CE8 ),
		SMS_BASILISK_4( Tpl.KNOCK, 0.28f, 0, 8, null, 538, 0x954AAE ),
		SMS_BASILISK_5( Tpl.EXECUTE, 0.27f, 0.28f, 0, null, 539, 0xDFAFEF ),
		// ── 소환수 계통 공용 기술 (수수한 능력 상승)
		SMK_M_POWER( Tpl.STAT_DMG, 0.07f, 0, 1, 1, 540, 0xFF9A7A, true ),
		SMK_M_GUARD( Tpl.STAT_DR, 1, 4, 1, 1, 541, 0x8AC8FF, true ),
		SMK_M_VIGOR( Tpl.STAT_HP, 0.1f, 0, 6, 2, 542, 0x8AF08A, true ),
		SMK_M_SENSE( Tpl.STAT_ACC, 2, 3, 10, 2, 543, 0xFFC86A, true ),
		SMK_M_STEADY( Tpl.DMG_REDUCE, 0.06f, 0, 14, 3, 544, 0xC0C8E0, true ),
		SMK_R_AIM( Tpl.STAT_ACC, 2, 3, 1, 1, 545, 0xFFC86A, true ),
		SMK_R_STEP( Tpl.STAT_EVA, 2, 3, 1, 1, 546, 0x8AC8FF, true ),
		SMK_R_RANGE( Tpl.RANGED_BONUS, 0.08f, 2, 6, 2, 547, 0xFFE080, true ),
		SMK_R_POWER( Tpl.STAT_DMG, 0.06f, 0, 10, 2, 548, 0xFF9A7A, true ),
		SMK_R_VIGOR( Tpl.STAT_HP, 0.08f, 0, 14, 3, 549, 0x8AF08A, true ),
		SMK_S_STEP( Tpl.STAT_EVA, 2, 3, 1, 1, 550, 0x8AC8FF, true ),
		SMK_S_WARD( Tpl.DMG_REDUCE, 0.04f, 0, 1, 1, 551, 0xC8A0FF, true ),
		SMK_S_VIGOR( Tpl.STAT_HP, 0.1f, 0, 6, 2, 552, 0x8AF08A, true ),
		SMK_S_GUARD( Tpl.STAT_DR, 1, 4, 10, 2, 553, 0xA0B0D0, true ),
		SMK_S_REST( Tpl.REGEN, 8, 0, 14, 3, 554, 0x70F070, true ),
		SMK_X_SENSE( Tpl.STAT_ACC, 2, 3, 1, 1, 555, 0xFFC86A, true ),
		SMK_X_GUARD( Tpl.STAT_DR, 1, 4, 1, 1, 556, 0x8AC8FF, true ),
		SMK_X_VIGOR( Tpl.STAT_HP, 0.09f, 0, 6, 2, 557, 0x8AF08A, true ),
		SMK_X_POWER( Tpl.STAT_DMG, 0.06f, 0, 10, 2, 558, 0xFF9A7A, true ),
		SMK_X_FLOW( Tpl.STAT_EVA, 2, 3, 14, 3, 559, 0x9AE8C0, true ),

		//진화한 모습이 타고나는 전용 능력 (EvolvedTraits, 아이콘은 tools/art-src/tamer_evo/icons.py)
		EV_PLAGUE( 560, 0xB4E04A, 0 ), EV_SPIT( 561, 0xA070E0, 9 ), EV_CONSTRICT( 562, 0xC89A58, 0 ), EV_FIRST_SHOT( 563, 0x6AC05A, 0 ),
		EV_BIG_CLAW( 564, 0xFF9040, 0 ), EV_SWALLOW( 565, 0xF2A83A, 0 ), EV_BONE_PATCH( 566, 0xE8E0C8, 0 ), EV_CAPACITOR( 567, 0x7AE8FF, 0 ),
		EV_SUBDUE( 568, 0xE05040, 0 ), EV_OVERFLOW( 569, 0xE03848, 0 ), EV_CURSE_SPREAD( 570, 0x9A6AF0, 0 ), EV_BROOD( 571, 0xB070E0, 0 ),
		EV_MOMENTUM( 572, 0xD84040, 0 ), EV_NEXT_THROW( 573, 0xF0B040, 0 ), EV_OVERDRIVE( 574, 0xFF9A3A, 40 ), EV_FORMATION( 575, 0xF0C850, 0 ),
		EV_PRAYER( 576, 0xE0506A, 10 ), EV_BLOODLINE( 577, 0xD03048, 0 ), EV_SHIELD_COUNTER( 578, 0xF0D070, 0 ), EV_BAT_FORM( 579, 0xC03060, 60 ),
		EV_DAZZLE( 580, 0xC0A0FF, 0 ), EV_CRYSTAL_PRISON( 581, 0x9AE4FF, 12 ), EV_THORN_BACK( 582, 0x8AC8FF, 0 ),

		//희귀 몬스터 전용 기술 (잡을 때부터 지니고 있고 가르칠 수 없음)
		BLOOD_FANG( BuffIndicator.BLEEDING ), IRON_HIDE( BuffIndicator.BARKSKIN ), ACID_BODY( BuffIndicator.OOZE ),
		SHADOW_HAND( BuffIndicator.SHADOWS ), EXILE_WILL( BuffIndicator.HERB_HEALING ), FLURRY( BuffIndicator.COMBO ),
		CORRODE( BuffIndicator.POISON ), CHAOS_TOUCH( BuffIndicator.WAND ), BLOOD_KISS( BuffIndicator.HEART ),
		COMMAND( BuffIndicator.CHALLENGE ), CHAMPION( BuffIndicator.CORRUPT );

		public final int minLevel, cost, cd, icon, tint;
		//고유 기술의 전용 아이콘 번호 (interfaces/partner_skills.png), 없으면 -1
		public final int uicon;
		public final Tpl tpl;
		public final float a, b;
		public final Class<? extends Buff> buff;
		public final boolean exclusive, unique;

		//일반 기술
		Skill( int minLevel, int cost, Tpl tpl, float a, float b, int cd, Class<? extends Buff> buff, int icon, int tint ){
			this.minLevel = minLevel; this.cost = cost; this.tpl = tpl; this.a = a; this.b = b; this.cd = cd; this.buff = buff;
			this.icon = icon; this.tint = tint; this.exclusive = false; this.unique = false; this.uicon = -1;
		}
		//고유 기술 (배울 레벨·점수는 종의 몇 번째 기술인지로 정함). 전용 아이콘과 빛깔
		Skill( Tpl tpl, float a, float b, int cd, Class<? extends Buff> buff, int uicon, int color ){
			this.minLevel = 0; this.cost = 0; this.tpl = tpl; this.a = a; this.b = b; this.cd = cd; this.buff = buff;
			this.icon = BuffIndicator.NONE; this.tint = color; this.exclusive = false; this.unique = true; this.uicon = uicon;
		}
		//소환수 계통 공용 기술 (배울 레벨·점수가 정해진 일반 기술, 전용 아이콘)
		Skill( Tpl tpl, float a, float b, int minLevel, int cost, int uicon, int color, boolean shared ){
			this.minLevel = minLevel; this.cost = cost; this.tpl = tpl; this.a = a; this.b = b; this.cd = 0; this.buff = null;
			this.icon = BuffIndicator.NONE; this.tint = color; this.exclusive = false; this.unique = false; this.uicon = uicon;
		}
		//전용 기술
		Skill( int icon ){
			this.minLevel = 0; this.cost = 0; this.tpl = Tpl.SPECIAL; this.a = 0; this.b = 0; this.cd = 0; this.buff = null;
			this.icon = icon; this.tint = G_; this.exclusive = true; this.unique = false; this.uicon = -1;
		}

		//진화한 모습의 전용 능력 (전용 아이콘과 빛깔)
		Skill( int uicon, int color, int cd ){
			this.minLevel = 0; this.cost = 0; this.tpl = Tpl.SPECIAL; this.a = 0; this.b = 0; this.cd = cd; this.buff = null;
			this.icon = BuffIndicator.NONE; this.tint = color; this.exclusive = true; this.unique = false; this.uicon = uicon;
		}

		public String title(){
			return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase( java.util.Locale.ENGLISH ) );
		}

		//설명: 전용 기술은 따로 쓴 글, 나머지는 효과 틀 + 수치로 만듦
		public String desc(){
			if (exclusive) return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc" );
			String bn = buff == null ? "" : Messages.get( buff, "name" );
			int pa = Math.round( a * 100 );
			switch (tpl){
				case STAT_ACC: case STAT_EVA: case STAT_DR:
					return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), (int) a, (int) b );
				case ON_HIT:
					if (buff == Bleeding.class || buff == Poison.class) return Messages.get( TamerPartner.class, "tpl_on_hit_lvl", pa, bn );
					return Messages.get( TamerPartner.class, "tpl_on_hit", pa, bn, (int) b );
				case HIT_EXTRA: return Messages.get( TamerPartner.class, "tpl_hit_extra", pa, Math.round( b * 100 ) );
				case PULSE_DEBUFF:
					if (buff == Poison.class || buff == Ooze.class) return Messages.get( TamerPartner.class, "tpl_pulse_debuff_lvl", (int) a, bn, cd );
					return Messages.get( TamerPartner.class, "tpl_pulse_debuff", (int) a, bn, (int) b, cd );
				case PULSE_DAMAGE:
					return Messages.get( TamerPartner.class, buff == null ? "tpl_pulse_damage" : "tpl_pulse_damage_buff", Math.round( b * 100 ), cd, bn );
				case DASH: return Messages.get( TamerPartner.class, "tpl_dash", (int) a, Math.round( b * 100 ), cd );
				case HEAL_SELF: return Messages.get( TamerPartner.class, "tpl_heal_self", pa, Math.round( b * 100 ), cd );
				case HEAL_ALLY: case BARRIER: case KNOCK: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), pa, cd );
				case BLINK: case PULL: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), (int) a, cd );
				case REGEN: return Messages.get( TamerPartner.class, "tpl_regen", (int) a );
				case RANGED_BONUS: return Messages.get( TamerPartner.class, (int) b <= 1 ? "tpl_ranged_bonus_any" : "tpl_ranged_bonus", pa, (int) b );
				case BARRAGE: return Messages.get( TamerPartner.class, "tpl_barrage", cd, Math.round( (a - 1) * 100 ) );
				case TAUNT: return Messages.get( TamerPartner.class, "tpl_taunt", (int) a, cd );
				case BONUS_VS: return Messages.get( TamerPartner.class, "tpl_bonus_vs", pa, bn );
				case SUMMON: return Messages.get( TamerPartner.class, "tpl_summon", (int) a, (int) b, cd, Messages.get( minionOf( this ), "name" ) );
				case COUNTER: case EXECUTE: case CHAIN: case DOUBLE:
					return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), pa, Math.round( b * 100 ) );
				case SHED: return Messages.get( TamerPartner.class, "tpl_shed", pa, Math.round( b * 100 ), cd );
				case MARK: case KILL_FRENZY: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), pa, (int) b );
				case DEVOUR: return Messages.get( TamerPartner.class, "tpl_devour", (int) a, (int) b );
				case LAST_STAND: case STEALTH_KILL: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), (int) b );
				case SHIELD_TAMER: return Messages.get( TamerPartner.class, "tpl_shield_tamer", pa, cd );
				case HASTE_ON_HIT: return Messages.get( TamerPartner.class, "tpl_haste_on_hit", (int) b, cd );
				case SPIT: return Messages.get( TamerPartner.class, "tpl_spit", (int) a, Math.round( b * 100 ), cd, bn );
				default: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), pa );
			}
		}

		public String shortDesc(){
			if (exclusive) return "";
			String bn = buff == null ? "" : Messages.get( buff, "name" );
			int pa = Math.round( a * 100 );
			switch (tpl){
				case ON_HIT: case PULSE_DEBUFF: case BONUS_VS:
					return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), tpl == Tpl.PULSE_DEBUFF ? (int) a : pa, bn );
				case HIT_EXTRA: return Messages.get( TamerPartner.class, "tplshort_hit_extra", pa, Math.round( b * 100 ) );
				case KNOCK: case BARRAGE: return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), cd );
				case REGEN: return Messages.get( TamerPartner.class, "tplshort_regen", (int) a );
				case STAT_ACC: case STAT_EVA: case STAT_DR: case PULSE_DAMAGE: case DASH: case HEAL_SELF: case HEAL_ALLY:
				case BARRIER: case BLINK: case PULL: case TAUNT:
				case SUMMON: case SHED: case LAST_STAND: case STEALTH_KILL: case SHIELD_TAMER: case HASTE_ON_HIT: case SPIT:
				case THORN_AURA: case FAINT_BURST: case DEVOUR: case MARK:
					return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ) );
				default: return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase( java.util.Locale.ENGLISH ), pa );
			}
		}

		public int icon(){ return icon; }
		public int tint(){ return tint; }

		//설명에 적힌 원거리 적용: 원거리형 동료의 '근접 공격 시' 효과는 원거리 공격에도 걸림
		public static ArrayList<Skill> pool( Kind k ){
			ArrayList<Skill> out = new ArrayList<>();
			switch (k){
				case MELEE: Collections.addAll( out, TACKLE, HARDEN, FANG, CHARGE, THORNS, DRAIN, FRENZY, QUAKE ); break;
				case RANGED: Collections.addAll( out, FOCUS, AGILITY, MARKSMAN, RECOVER, BARRAGE, SHIELD, VULN_SHOT ); break;
				case SPECIAL: Collections.addAll( out, HOWL, AGILITY, RECOVER, MEND, SNARE, SHIELD, HEX_AURA, DRAIN ); break;
				default: break;   //중거리형은 소환수만 (SUMMON_POOL)
			}
			return out;
		}
	}

	// ───────────────────────── 지휘관의 지시 ─────────────────────────

	public static final int ORDER_NONE = 0, ORDER_HOLD = 1, ORDER_GUARD = 2,
			ORDER_POST = 3;   //계약의 인장: 말린 장미처럼 그 자리로 먼저 간 뒤 지킴

	// ───────────────────────── 진화 ─────────────────────────

	//진화: 어떤 몬스터가 몇 레벨에 무엇으로 바뀌는지 (원래 나오는 깊이 = 진화한 모습의 능력치 기준 레벨)
	public static class Evolution {
		public final Class<? extends Mob> to;
		public final int level, nativeLvl;
		Evolution( Class<? extends Mob> to, int level, int nativeLvl ){
			this.to = to; this.level = level; this.nativeLvl = nativeLvl;
		}
	}
	//한 몬스터가 여러 갈래로 진화할 수 있음 (하수구 몬스터는 둘 — 갈래의 레벨을 같게 두어 한쪽이 먼저 열리지 않게).
	//nativeLvl 0 = 원래 몬스터의 기준 레벨을 그대로 이어받음 (EvolvedMobs의 능력치는 원래 몬스터와 같은 깊이 기준)
	private static final HashMap<Class<? extends Mob>, ArrayList<Evolution>> EVOLUTIONS = new HashMap<>();
	private static void evo( Class<? extends Mob> from, Class<? extends Mob> to, int level, int nativeLvl ){
		if (!EVOLUTIONS.containsKey( from )) EVOLUTIONS.put( from, new ArrayList<Evolution>() );
		EVOLUTIONS.get( from ).add( new Evolution( to, level, nativeLvl ) );
	}
	static {
		//하수구: 원작의 희귀 변종·상위 몬스터(희귀 변종이 되면 그 전용 기술도 얻음)와 새 모습, 두 갈래
		//(던전에서 잡은 희귀 변종 — 알비노 쥐·소라게·놀 추방자 등 — 은 이미 진화한 셈이라 갈래가 없음)
		evo( Rat.class, Albino.class, 6, 1 );
		evo( Rat.class, EvolvedMobs.PlagueRat.class, 6, 0 );
		evo( Snake.class, EvolvedMobs.Cobra.class, 7, 0 );
		evo( Snake.class, EvolvedMobs.Python.class, 7, 0 );
		evo( Crab.class, HermitCrab.class, 8, 3 );
		evo( Crab.class, EvolvedMobs.FiddlerCrab.class, 8, 0 );
		evo( Gnoll.class, Brute.class, 11, 11 );
		evo( Gnoll.class, EvolvedMobs.GnollArcher.class, 11, 0 );
		evo( Slime.class, GiantSlime.class, 15, 15 );
		evo( Slime.class, EvolvedMobs.PredatorSlime.class, 15, 0 );
		evo( CausticSlime.class, GiantSlime.class, 15, 15 );
		evo( CausticSlime.class, EvolvedMobs.PredatorSlime.class, 15, 0 );
		//감옥
		evo( Skeleton.class, EvolvedMobs.SkeletonWarrior.class, 12, 0 );
		evo( Thief.class, Bandit.class, 10, 6 );
		evo( DM100.class, EvolvedMobs.DM150.class, 13, 0 );
		evo( Guard.class, EvolvedMobs.GuardCaptain.class, 14, 0 );
		//광산
		evo( Bat.class, EvolvedMobs.GreatBat.class, 17, 0 );
		evo( Brute.class, ArmoredBrute.class, 18, 11 );
		evo( Shaman.RedShaman.class, EvolvedMobs.HighShaman.class, 18, 0 );
		evo( Shaman.BlueShaman.class, EvolvedMobs.HighShaman.class, 18, 0 );
		evo( Shaman.PurpleShaman.class, EvolvedMobs.HighShaman.class, 18, 0 );
		evo( Spinner.class, EvolvedMobs.SpiderQueen.class, 19, 0 );
		evo( DM200.class, DM201.class, 18, 13 );
		//놀 제국
		evo( GnollScout.class, EvolvedMobs.GnollAssassin.class, 17, 0 );
		evo( GnollJavelineer.class, EvolvedMobs.JavelinCaptain.class, 18, 0 );
		evo( ScrapGnoll.class, EvolvedMobs.SteelGnoll.class, 19, 0 );
		evo( GnollCenturion.class, EvolvedMobs.GnollLegate.class, 20, 0 );
		//흡혈귀의 성
		evo( BloodPriest.class, EvolvedMobs.BloodBishop.class, 18, 0 );
		evo( BloodSpider.class, EvolvedMobs.WidowSpider.class, 19, 0 );
		evo( CastleKnight.class, EvolvedMobs.RoyalGuard.class, 19, 0 );
		evo( VampireBride.class, EvolvedMobs.VampireCountess.class, 20, 0 );
		//수정 광맥
		evo( CrystalVeinMobs.CrystalBat.class, EvolvedMobs.PrismBat.class, 17, 0 );
		evo( CrystalVeinMobs.CrystalBrute.class, CrystalVeinMobs.CrystalArmoredBrute.class, 18, 0 );
		evo( CrystalVeinMobs.CrystalRedShaman.class, EvolvedMobs.CrystalHighShaman.class, 18, 0 );
		evo( CrystalVeinMobs.CrystalBlueShaman.class, EvolvedMobs.CrystalHighShaman.class, 18, 0 );
		evo( CrystalVeinMobs.CrystalPurpleShaman.class, EvolvedMobs.CrystalHighShaman.class, 18, 0 );
		evo( CrystalVeinMobs.CrystalSpinner.class, EvolvedMobs.ThornSpider.class, 19, 0 );
		evo( CrystalVeinMobs.CrystalDM200.class, CrystalVeinMobs.CrystalDM201.class, 18, 0 );
		//도시·악마의 전당
		evo( Elemental.FireElemental.class, Elemental.ChaosElemental.class, 20, 16 );
		evo( Elemental.FrostElemental.class, Elemental.ChaosElemental.class, 20, 16 );
		evo( Elemental.ShockElemental.class, Elemental.ChaosElemental.class, 20, 16 );
		evo( Monk.class, Senior.class, 21, 16 );
		evo( Scorpio.class, Acidic.class, 26, 21 );
	}

	//진화한 모습의 전용 기술 (희귀 변종이면)
	public static Skill exclusiveOf( Class<? extends Mob> cls ){
		return EXCLUSIVE.get( cls );
	}

	//그 모습이 되면 얻는 전용 능력 (진화한 모습이 타고나는 것, 없으면 희귀 변종의 전용 기술)
	public static Skill traitOf( Class<? extends Mob> cls ){
		Skill s = EvolvedTraits.of( cls );
		return s != null ? s : exclusiveOf( cls );
	}

	//이 동료가 진화할 수 있는 모습들 (없으면 빈 목록)
	public static ArrayList<Evolution> evolutionsOf( Mob m ){
		ArrayList<Evolution> out = new ArrayList<>();
		if (m != null && bond( m ) != null && EVOLUTIONS.containsKey( m.getClass() )) out.addAll( EVOLUTIONS.get( m.getClass() ) );
		return out;
	}

	public static boolean canEvolve( Mob m, Evolution e ){
		Bond b = bond( m );
		return e != null && b != null && b.level >= e.level;
	}

	//불러내는 기술이 부르는 몬스터
	public static Class<? extends Mob> minionOf( Skill s ){
		switch (s){
			case RAT_SWARM: return Rat.class;
			default: return Slime.class;
		}
	}

	//고유 기술 배울 레벨·훈련 점수 (종의 첫째·둘째·셋째 기술)
	public static final int[] UNIQUE_LEVEL = { 5, 12, 20 }, UNIQUE_COST = { 2, 3, 4 };
	//소환수는 고유 기술 5개
	public static final int[] UNIQUE_LEVEL5 = { 3, 8, 14, 20, 26 }, UNIQUE_COST5 = { 1, 2, 2, 3, 4 };

	//소환수 계통 공용 기술 (수수한 능력 상승 — 근접·원거리·지원 계통마다 5개)
	private static final HashMap<Kind, Skill[]> SUMMON_POOL = new HashMap<>();
	static {
		//소환수 계통 공용 기술 묶음 (gen_summon.py)
		SUMMON_POOL.put( Kind.MELEE, new Skill[]{ Skill.SMK_M_POWER, Skill.SMK_M_GUARD, Skill.SMK_M_VIGOR, Skill.SMK_M_SENSE, Skill.SMK_M_STEADY } );
		SUMMON_POOL.put( Kind.RANGED, new Skill[]{ Skill.SMK_R_AIM, Skill.SMK_R_STEP, Skill.SMK_R_RANGE, Skill.SMK_R_POWER, Skill.SMK_R_VIGOR } );
		SUMMON_POOL.put( Kind.SPECIAL, new Skill[]{ Skill.SMK_S_STEP, Skill.SMK_S_WARD, Skill.SMK_S_VIGOR, Skill.SMK_S_GUARD, Skill.SMK_S_REST } );
		SUMMON_POOL.put( Kind.MID, new Skill[]{ Skill.SMK_X_SENSE, Skill.SMK_X_GUARD, Skill.SMK_X_VIGOR, Skill.SMK_X_POWER, Skill.SMK_X_FLOW } );
		//묶음 끝
	}

	public static boolean isSummonSpecies( Species sp ){
		return sp != null && sp.name().startsWith( "SM_" );
	}

	//몬스터 종: 유형과 고유 기술 3개
	public enum Species {
		RAT( Kind.MELEE, Skill.RAT_SWARM, Skill.RAT_GNAW, Skill.RAT_SCAVENGE ),
		SNAKE( Kind.MELEE, Skill.SNAKE_VENOM, Skill.SNAKE_COIL, Skill.SNAKE_SHED ),
		GNOLL( Kind.MELEE, Skill.GNOLL_SPEAR, Skill.GNOLL_YELL, Skill.GNOLL_HUNT ),
		CRAB( Kind.MELEE, Skill.CRAB_PINCH, Skill.CRAB_REGROW, Skill.CRAB_BUBBLE ),
		SLIME( Kind.SPECIAL, Skill.SLIME_DEVOUR, Skill.SLIME_SPRAY, Skill.SLIME_SPLIT ),
		GIANT_SLIME( Kind.MELEE, Skill.GSLIME_ENGULF, Skill.GSLIME_QUAKE, Skill.GSLIME_MITOSIS ),
		SKELETON( Kind.MELEE, Skill.SKEL_RATTLE, Skill.SKEL_UNDYING, Skill.SKEL_EXECUTE ),
		THIEF( Kind.SPECIAL, Skill.THIEF_PICK, Skill.THIEF_FEINT, Skill.THIEF_VANISH ),
		DM100( Kind.RANGED, Skill.DM100_CHAIN, Skill.DM100_SURGE, Skill.DM100_CIRCUIT ),
		GUARD( Kind.SPECIAL, Skill.GUARD_TAUNT, Skill.GUARD_PRESS, Skill.GUARD_ESCORT ),
		BAT( Kind.MELEE, Skill.BAT_DIVE, Skill.BAT_FLUTTER, Skill.BAT_SONIC ),
		BRUTE( Kind.MELEE, Skill.BRUTE_MENACE, Skill.BRUTE_STOMP, Skill.BRUTE_RAMPAGE ),
		SHAMAN( Kind.RANGED, Skill.SHAMAN_FOCUS, Skill.SHAMAN_CHANT, Skill.SHAMAN_TWIN ),
		SPINNER( Kind.SPECIAL, Skill.SPIN_SILK, Skill.SPIN_PREY, Skill.SPIN_AMBUSH ),
		DM200( Kind.SPECIAL, Skill.DM200_PLATE, Skill.DM200_REPAIR, Skill.DM200_RAM ),
		ELEMENTAL( Kind.SPECIAL, Skill.ELEM_BURST, Skill.ELEM_ARMOR, Skill.ELEM_AURA ),
		MONK( Kind.MELEE, Skill.MONK_PRESSURE, Skill.MONK_COMBO, Skill.MONK_MEDITATE ),
		WARLOCK( Kind.RANGED, Skill.WARLOCK_HEX, Skill.WARLOCK_SIPHON, Skill.WARLOCK_CURSE ),
		GOLEM( Kind.SPECIAL, Skill.GOLEM_GUARD, Skill.GOLEM_STONE, Skill.GOLEM_SLAM ),
		SUCCUBUS( Kind.SPECIAL, Skill.SUCC_ADORE, Skill.SUCC_DANCE, Skill.SUCC_KISS ),
		EYE( Kind.RANGED, Skill.EYE_PIERCE, Skill.EYE_DREAD, Skill.EYE_MARK ),
		SCORPIO( Kind.RANGED, Skill.SCORP_STING, Skill.SCORP_SPINES, Skill.SCORP_SNIPE ),
		RIPPER( Kind.MELEE, Skill.RIP_HUNT, Skill.RIP_THIRST, Skill.RIP_FURY ),
		GNOLL_SCOUT( Kind.MELEE, Skill.SCOUT_STEP, Skill.SCOUT_AMBUSH, Skill.SCOUT_CHASE ),
		JAVELINEER( Kind.RANGED, Skill.JAV_PRACTICE, Skill.JAV_PIERCE, Skill.JAV_VOLLEY ),
		SCRAP_GNOLL( Kind.MELEE, Skill.SCRAP_SPIKES, Skill.SCRAP_SWING, Skill.SCRAP_BLAST ),
		CENTURION( Kind.MELEE, Skill.CENT_PHALANX, Skill.CENT_ORDER, Skill.CENT_WARCRY ),
		KNIGHT( Kind.MELEE, Skill.KNIGHT_VALOR, Skill.KNIGHT_CHARGE, Skill.KNIGHT_CLEAVE ),
		BRIDE( Kind.SPECIAL, Skill.BRIDE_NIGHT, Skill.BRIDE_ADORE, Skill.BRIDE_VEIL ),
		STATUE( Kind.MELEE, Skill.STATUE_GUARD, Skill.STATUE_STONE, Skill.STATUE_RIPOSTE ),
		MIMIC( Kind.MELEE, Skill.MIMIC_GULP, Skill.MIMIC_LID, Skill.MIMIC_SNAP ),
		WRAITH( Kind.SPECIAL, Skill.WRAITH_CHILL, Skill.WRAITH_WAIL, Skill.WRAITH_SIPHON ),
		PIRANHA( Kind.MELEE, Skill.PIR_BITE, Skill.PIR_FRENZY, Skill.PIR_FEAST ),
		CRYSTAL_GUARDIAN( Kind.MELEE, Skill.CG_SHARDS, Skill.CG_MIRROR, Skill.CG_REFORM ),
		CRYSTAL_WISP( Kind.RANGED, Skill.CW_PRISM, Skill.CW_FLASH, Skill.CW_REFRACT ),
		GNOLL_GUARD( Kind.MELEE, Skill.GG_RIPOSTE, Skill.GG_THRUST, Skill.GG_SHOUT ),
		GNOLL_SAPPER( Kind.SPECIAL, Skill.SAP_TREMOR, Skill.SAP_ROCK, Skill.SAP_PICK ),
		// 소환사의 소환수 (종마다 고유 기술 5개)
		SM_SLIME( Kind.MELEE, Skill.SMS_SLIME_BOUNCE, Skill.SMS_SLIME_JELLY, Skill.SMS_SLIME_STICK, Skill.SMS_SLIME_REFORM, Skill.SMS_SLIME_SPLASH ),
		SM_BLUE_SLIME( Kind.MELEE, Skill.SMS_BSLIME_CHILL, Skill.SMS_BSLIME_FROST, Skill.SMS_BSLIME_RIPPLE, Skill.SMS_BSLIME_DEW, Skill.SMS_BSLIME_SHELL ),
		SM_RED_SLIME( Kind.MELEE, Skill.SMS_RSLIME_EMBER, Skill.SMS_RSLIME_WARM, Skill.SMS_RSLIME_FLARE, Skill.SMS_RSLIME_RAGE, Skill.SMS_RSLIME_POP ),
		SM_BLACK_SLIME( Kind.MELEE, Skill.SMS_KSLIME_SHADE, Skill.SMS_KSLIME_GULP, Skill.SMS_KSLIME_DIM, Skill.SMS_KSLIME_DREAD, Skill.SMS_KSLIME_SIPHON ),
		SM_GOBLIN( Kind.MELEE, Skill.SMS_GOB_STAB, Skill.SMS_GOB_FILCH, Skill.SMS_GOB_DODGE, Skill.SMS_GOB_GANG, Skill.SMS_GOB_FLEE ),
		SM_EARTH_WISP( Kind.MELEE, Skill.SMS_EWISP_PEBBLE, Skill.SMS_EWISP_HARD, Skill.SMS_EWISP_MOSS, Skill.SMS_EWISP_TREMOR, Skill.SMS_EWISP_GUARD ),
		SM_FAIRY( Kind.SPECIAL, Skill.SMS_FAIRY_DUST, Skill.SMS_FAIRY_MEND, Skill.SMS_FAIRY_FLIT, Skill.SMS_FAIRY_BLESS, Skill.SMS_FAIRY_PRANK ),
		SM_MUD_GOLEM( Kind.MELEE, Skill.SMS_MUD_SQUELCH, Skill.SMS_MUD_THICK, Skill.SMS_MUD_MIRE, Skill.SMS_MUD_PATCH, Skill.SMS_MUD_SLAM ),
		SM_HORN_RABBIT( Kind.MELEE, Skill.SMS_RAB_GORE, Skill.SMS_RAB_HOP, Skill.SMS_RAB_EARS, Skill.SMS_RAB_KICK, Skill.SMS_RAB_RUSH ),
		SM_MUSHLING( Kind.MELEE, Skill.SMS_MUSH_SPORE, Skill.SMS_MUSH_CAP, Skill.SMS_MUSH_CLOUD, Skill.SMS_MUSH_ROOT, Skill.SMS_MUSH_SLEEP ),
		SM_FIREFLY( Kind.RANGED, Skill.SMS_FLY_GLOW, Skill.SMS_FLY_DAZZLE, Skill.SMS_FLY_FLUTTER, Skill.SMS_FLY_SWARM, Skill.SMS_FLY_LANTERN ),
		SM_STONE_GOLEM( Kind.MELEE, Skill.SMS_SGOLEM_WALL, Skill.SMS_SGOLEM_PLATE, Skill.SMS_SGOLEM_SLAM, Skill.SMS_SGOLEM_RUNE, Skill.SMS_SGOLEM_GRIND ),
		SM_KOBOLD( Kind.MELEE, Skill.SMS_KOB_SPEAR, Skill.SMS_KOB_PACK, Skill.SMS_KOB_TRAP, Skill.SMS_KOB_SCALES, Skill.SMS_KOB_FRENZY ),
		SM_GOBLIN_SHAMAN( Kind.RANGED, Skill.SMS_GSHA_FIRE, Skill.SMS_GSHA_TOTEM, Skill.SMS_GSHA_CHANT, Skill.SMS_GSHA_TWIN, Skill.SMS_GSHA_WARD ),
		SM_GRAY_WOLF( Kind.MELEE, Skill.SMS_WOLF_BITE, Skill.SMS_WOLF_HOWL, Skill.SMS_WOLF_POUNCE, Skill.SMS_WOLF_HUNT, Skill.SMS_WOLF_THROAT ),
		SM_SPIKE_TURTLE( Kind.MELEE, Skill.SMS_TUR_SHELL, Skill.SMS_TUR_SPIKES, Skill.SMS_TUR_SNAP, Skill.SMS_TUR_SLOW, Skill.SMS_TUR_THORN ),
		SM_SAPLING( Kind.MELEE, Skill.SMS_SAP_ROOT, Skill.SMS_SAP_BARK, Skill.SMS_SAP_SUN, Skill.SMS_SAP_BRANCH, Skill.SMS_SAP_GROVE ),
		SM_FROG_KNIGHT( Kind.MELEE, Skill.SMS_FROG_TONGUE, Skill.SMS_FROG_PAD, Skill.SMS_FROG_LEAP, Skill.SMS_FROG_RIPOSTE, Skill.SMS_FROG_SLIME ),
		SM_COCKATRICE( Kind.MELEE, Skill.SMS_COCK_PECK, Skill.SMS_COCK_GLARE, Skill.SMS_COCK_TAIL, Skill.SMS_COCK_CROW, Skill.SMS_COCK_WING ),
		SM_LIZARDMAN( Kind.MELEE, Skill.SMS_LIZ_REGEN, Skill.SMS_LIZ_SLASH, Skill.SMS_LIZ_TAIL, Skill.SMS_LIZ_SCALES, Skill.SMS_LIZ_SHED ),
		SM_ROCK_GOLEM( Kind.MELEE, Skill.SMS_RGOLEM_CRUSH, Skill.SMS_RGOLEM_CRYSTAL, Skill.SMS_RGOLEM_QUAKE, Skill.SMS_RGOLEM_ANCHOR, Skill.SMS_RGOLEM_GUARD ),
		SM_MAGITECH( Kind.RANGED, Skill.SMS_MAGI_ARC, Skill.SMS_MAGI_LENS, Skill.SMS_MAGI_SHIELD, Skill.SMS_MAGI_OVERLOAD, Skill.SMS_MAGI_REPAIR ),
		SM_ELF_ARCHER( Kind.RANGED, Skill.SMS_ELF_EYE, Skill.SMS_ELF_VOLLEY, Skill.SMS_ELF_STEP, Skill.SMS_ELF_PIN, Skill.SMS_ELF_SONG ),
		SM_ORC_WARRIOR( Kind.MELEE, Skill.SMS_ORC_RAGE, Skill.SMS_ORC_AXE, Skill.SMS_ORC_ROAR, Skill.SMS_ORC_THICK, Skill.SMS_ORC_FEAST ),
		SM_CENTAUR( Kind.RANGED, Skill.SMS_CEN_GALLOP, Skill.SMS_CEN_HOOF, Skill.SMS_CEN_LEG, Skill.SMS_CEN_PLAINS, Skill.SMS_CEN_STAMINA ),
		SM_SALAMANDER( Kind.MID, Skill.SMS_SAL_SCORCH, Skill.SMS_SAL_BLAZE, Skill.SMS_SAL_HEAT, Skill.SMS_SAL_MAGMA, Skill.SMS_SAL_SPIT ),
		SM_DARK_ELF( Kind.MELEE, Skill.SMS_DELF_SHADOW, Skill.SMS_DELF_VEIN, Skill.SMS_DELF_FADE, Skill.SMS_DELF_DANCE, Skill.SMS_DELF_FINISH ),
		SM_MONOLITH_GOLEM( Kind.MELEE, Skill.SMS_MONO_BULWARK, Skill.SMS_MONO_RUNE, Skill.SMS_MONO_GUARD, Skill.SMS_MONO_QUAKE, Skill.SMS_MONO_TAUNT ),
		SM_MINOTAUR( Kind.MELEE, Skill.SMS_MINO_GORE, Skill.SMS_MINO_AXE, Skill.SMS_MINO_RAGE, Skill.SMS_MINO_STOMP, Skill.SMS_MINO_FEAST ),
		SM_HARPY( Kind.MELEE, Skill.SMS_HARP_TALON, Skill.SMS_HARP_DIVE, Skill.SMS_HARP_SHRIEK, Skill.SMS_HARP_GUST, Skill.SMS_HARP_SKY ),
		SM_SIREN( Kind.RANGED, Skill.SMS_SIR_LULL, Skill.SMS_SIR_CHARM, Skill.SMS_SIR_ECHO, Skill.SMS_SIR_TIDE, Skill.SMS_SIR_HIGH ),
		SM_MERMAID( Kind.SPECIAL, Skill.SMS_MER_HEAL, Skill.SMS_MER_BUBBLE, Skill.SMS_MER_WAVE, Skill.SMS_MER_PEARL, Skill.SMS_MER_CHILL ),
		SM_GRIFFIN( Kind.MELEE, Skill.SMS_GRIF_DIVE, Skill.SMS_GRIF_TALON, Skill.SMS_GRIF_SCREECH, Skill.SMS_GRIF_WINGS, Skill.SMS_GRIF_PRIDE ),
		SM_UNICORN( Kind.SPECIAL, Skill.SMS_UNI_HORN, Skill.SMS_UNI_PURE, Skill.SMS_UNI_RAINBOW, Skill.SMS_UNI_CHARGE, Skill.SMS_UNI_GRACE ),
		SM_DULLAHAN( Kind.MELEE, Skill.SMS_DUL_DREAD, Skill.SMS_DUL_SOUL, Skill.SMS_DUL_UNDYING, Skill.SMS_DUL_WAIL, Skill.SMS_DUL_EXECUTE ),
		SM_ASTREA( Kind.MELEE, Skill.SMS_AST_FLASH, Skill.SMS_AST_CLEAVE, Skill.SMS_AST_PARRY, Skill.SMS_AST_FOCUS, Skill.SMS_AST_FINISH ),
		SM_LUNARIS( Kind.RANGED, Skill.SMS_LUN_STAR, Skill.SMS_LUN_METEOR, Skill.SMS_LUN_TWIN, Skill.SMS_LUN_VEIL, Skill.SMS_LUN_CURSE ),
		SM_ELYSIA( Kind.SPECIAL, Skill.SMS_ELY_PRAYER, Skill.SMS_ELY_SANCT, Skill.SMS_ELY_LIGHT, Skill.SMS_ELY_GRACE, Skill.SMS_ELY_SMITE ),
		SM_GARON( Kind.MELEE, Skill.SMS_GAR_SLAY, Skill.SMS_GAR_GREAT, Skill.SMS_GAR_SCAR, Skill.SMS_GAR_ARMOR, Skill.SMS_GAR_BREAK ),
		SM_SILPHINA( Kind.RANGED, Skill.SMS_SIL_GALE, Skill.SMS_SIL_WIND, Skill.SMS_SIL_STEP, Skill.SMS_SIL_BOLT, Skill.SMS_SIL_PIN ),
		SM_BARKAN( Kind.MELEE, Skill.SMS_BAR_WALL, Skill.SMS_BAR_GUARD, Skill.SMS_BAR_BASH, Skill.SMS_BAR_HOLD, Skill.SMS_BAR_SPIKE ),
		SM_KAEL( Kind.MID, Skill.SMS_KAEL_TWIN, Skill.SMS_KAEL_VEIN, Skill.SMS_KAEL_SHADOW, Skill.SMS_KAEL_VANISH, Skill.SMS_KAEL_MARK ),
		SM_FREYA( Kind.RANGED, Skill.SMS_FRE_ICE, Skill.SMS_FRE_BLIZZ, Skill.SMS_FRE_CROWN, Skill.SMS_FRE_SHARD, Skill.SMS_FRE_FROST ),
		SM_SLIME_HEAP( Kind.MELEE, Skill.SMS_SLIME_HEAP_1, Skill.SMS_SLIME_HEAP_2, Skill.SMS_SLIME_HEAP_3, Skill.SMS_SLIME_HEAP_4, Skill.SMS_SLIME_HEAP_5 ),
		SM_HELM_SLIME( Kind.MELEE, Skill.SMS_HELM_SLIME_1, Skill.SMS_HELM_SLIME_2, Skill.SMS_HELM_SLIME_3, Skill.SMS_HELM_SLIME_4, Skill.SMS_HELM_SLIME_5 ),
		SM_SLIME_KING( Kind.MELEE, Skill.SMS_SLIME_KING_1, Skill.SMS_SLIME_KING_2, Skill.SMS_SLIME_KING_3, Skill.SMS_SLIME_KING_4, Skill.SMS_SLIME_KING_5 ),
		SM_FROST_SLIME( Kind.MELEE, Skill.SMS_FROST_SLIME_1, Skill.SMS_FROST_SLIME_2, Skill.SMS_FROST_SLIME_3, Skill.SMS_FROST_SLIME_4, Skill.SMS_FROST_SLIME_5 ),
		SM_CRYSTAL_SLIME( Kind.MELEE, Skill.SMS_CRYSTAL_SLIME_1, Skill.SMS_CRYSTAL_SLIME_2, Skill.SMS_CRYSTAL_SLIME_3, Skill.SMS_CRYSTAL_SLIME_4, Skill.SMS_CRYSTAL_SLIME_5 ),
		SM_GLACIER_SLIME( Kind.MELEE, Skill.SMS_GLACIER_SLIME_1, Skill.SMS_GLACIER_SLIME_2, Skill.SMS_GLACIER_SLIME_3, Skill.SMS_GLACIER_SLIME_4, Skill.SMS_GLACIER_SLIME_5 ),
		SM_FLAME_SLIME( Kind.MELEE, Skill.SMS_FLAME_SLIME_1, Skill.SMS_FLAME_SLIME_2, Skill.SMS_FLAME_SLIME_3, Skill.SMS_FLAME_SLIME_4, Skill.SMS_FLAME_SLIME_5 ),
		SM_LAVA_SLIME( Kind.MELEE, Skill.SMS_LAVA_SLIME_1, Skill.SMS_LAVA_SLIME_2, Skill.SMS_LAVA_SLIME_3, Skill.SMS_LAVA_SLIME_4, Skill.SMS_LAVA_SLIME_5 ),
		SM_VOLCANO_SLIME( Kind.MID, Skill.SMS_VOLCANO_SLIME_1, Skill.SMS_VOLCANO_SLIME_2, Skill.SMS_VOLCANO_SLIME_3, Skill.SMS_VOLCANO_SLIME_4, Skill.SMS_VOLCANO_SLIME_5 ),
		SM_SHADOW_SLIME( Kind.MELEE, Skill.SMS_SHADOW_SLIME_1, Skill.SMS_SHADOW_SLIME_2, Skill.SMS_SHADOW_SLIME_3, Skill.SMS_SHADOW_SLIME_4, Skill.SMS_SHADOW_SLIME_5 ),
		SM_VOID_SLIME( Kind.MELEE, Skill.SMS_VOID_SLIME_1, Skill.SMS_VOID_SLIME_2, Skill.SMS_VOID_SLIME_3, Skill.SMS_VOID_SLIME_4, Skill.SMS_VOID_SLIME_5 ),
		SM_ABYSS_SLIME( Kind.MID, Skill.SMS_ABYSS_SLIME_1, Skill.SMS_ABYSS_SLIME_2, Skill.SMS_ABYSS_SLIME_3, Skill.SMS_ABYSS_SLIME_4, Skill.SMS_ABYSS_SLIME_5 ),
		SM_GOBLIN_WARLOCK( Kind.RANGED, Skill.SMS_GOBLIN_WARLOCK_1, Skill.SMS_GOBLIN_WARLOCK_2, Skill.SMS_GOBLIN_WARLOCK_3, Skill.SMS_GOBLIN_WARLOCK_4, Skill.SMS_GOBLIN_WARLOCK_5 ),
		SM_GOBLIN_KING( Kind.MID, Skill.SMS_GOBLIN_KING_1, Skill.SMS_GOBLIN_KING_2, Skill.SMS_GOBLIN_KING_3, Skill.SMS_GOBLIN_KING_4, Skill.SMS_GOBLIN_KING_5 ),
		SM_ROCK_SPIRIT( Kind.MELEE, Skill.SMS_ROCK_SPIRIT_1, Skill.SMS_ROCK_SPIRIT_2, Skill.SMS_ROCK_SPIRIT_3, Skill.SMS_ROCK_SPIRIT_4, Skill.SMS_ROCK_SPIRIT_5 ),
		SM_EARTH_SPIRIT( Kind.MELEE, Skill.SMS_EARTH_SPIRIT_1, Skill.SMS_EARTH_SPIRIT_2, Skill.SMS_EARTH_SPIRIT_3, Skill.SMS_EARTH_SPIRIT_4, Skill.SMS_EARTH_SPIRIT_5 ),
		SM_EARTH_LORD( Kind.MID, Skill.SMS_EARTH_LORD_1, Skill.SMS_EARTH_LORD_2, Skill.SMS_EARTH_LORD_3, Skill.SMS_EARTH_LORD_4, Skill.SMS_EARTH_LORD_5 ),
		SM_FLOWER_FAIRY( Kind.SPECIAL, Skill.SMS_FLOWER_FAIRY_1, Skill.SMS_FLOWER_FAIRY_2, Skill.SMS_FLOWER_FAIRY_3, Skill.SMS_FLOWER_FAIRY_4, Skill.SMS_FLOWER_FAIRY_5 ),
		SM_FAIRY_PRINCESS( Kind.SPECIAL, Skill.SMS_FAIRY_PRINCESS_1, Skill.SMS_FAIRY_PRINCESS_2, Skill.SMS_FAIRY_PRINCESS_3, Skill.SMS_FAIRY_PRINCESS_4, Skill.SMS_FAIRY_PRINCESS_5 ),
		SM_FAIRY_QUEEN( Kind.SPECIAL, Skill.SMS_FAIRY_QUEEN_1, Skill.SMS_FAIRY_QUEEN_2, Skill.SMS_FAIRY_QUEEN_3, Skill.SMS_FAIRY_QUEEN_4, Skill.SMS_FAIRY_QUEEN_5 ),
		SM_THUNDER_RABBIT( Kind.MELEE, Skill.SMS_THUNDER_RABBIT_1, Skill.SMS_THUNDER_RABBIT_2, Skill.SMS_THUNDER_RABBIT_3, Skill.SMS_THUNDER_RABBIT_4, Skill.SMS_THUNDER_RABBIT_5 ),
		SM_WAR_RABBIT( Kind.MELEE, Skill.SMS_WAR_RABBIT_1, Skill.SMS_WAR_RABBIT_2, Skill.SMS_WAR_RABBIT_3, Skill.SMS_WAR_RABBIT_4, Skill.SMS_WAR_RABBIT_5 ),
		SM_MOON_RABBIT( Kind.MELEE, Skill.SMS_MOON_RABBIT_1, Skill.SMS_MOON_RABBIT_2, Skill.SMS_MOON_RABBIT_3, Skill.SMS_MOON_RABBIT_4, Skill.SMS_MOON_RABBIT_5 ),
		SM_MUSH_BRAWLER( Kind.MELEE, Skill.SMS_MUSH_BRAWLER_1, Skill.SMS_MUSH_BRAWLER_2, Skill.SMS_MUSH_BRAWLER_3, Skill.SMS_MUSH_BRAWLER_4, Skill.SMS_MUSH_BRAWLER_5 ),
		SM_MUSH_KNIGHT( Kind.MELEE, Skill.SMS_MUSH_KNIGHT_1, Skill.SMS_MUSH_KNIGHT_2, Skill.SMS_MUSH_KNIGHT_3, Skill.SMS_MUSH_KNIGHT_4, Skill.SMS_MUSH_KNIGHT_5 ),
		SM_MUSH_LORD( Kind.MID, Skill.SMS_MUSH_LORD_1, Skill.SMS_MUSH_LORD_2, Skill.SMS_MUSH_LORD_3, Skill.SMS_MUSH_LORD_4, Skill.SMS_MUSH_LORD_5 ),
		SM_LANTERN_FLY( Kind.RANGED, Skill.SMS_LANTERN_FLY_1, Skill.SMS_LANTERN_FLY_2, Skill.SMS_LANTERN_FLY_3, Skill.SMS_LANTERN_FLY_4, Skill.SMS_LANTERN_FLY_5 ),
		SM_STAR_FLY( Kind.RANGED, Skill.SMS_STAR_FLY_1, Skill.SMS_STAR_FLY_2, Skill.SMS_STAR_FLY_3, Skill.SMS_STAR_FLY_4, Skill.SMS_STAR_FLY_5 ),
		SM_AURORA_FLY( Kind.RANGED, Skill.SMS_AURORA_FLY_1, Skill.SMS_AURORA_FLY_2, Skill.SMS_AURORA_FLY_3, Skill.SMS_AURORA_FLY_4, Skill.SMS_AURORA_FLY_5 ),
		SM_KOBOLD_CAPTAIN( Kind.MELEE, Skill.SMS_KOBOLD_CAPTAIN_1, Skill.SMS_KOBOLD_CAPTAIN_2, Skill.SMS_KOBOLD_CAPTAIN_3, Skill.SMS_KOBOLD_CAPTAIN_4, Skill.SMS_KOBOLD_CAPTAIN_5 ),
		SM_DRAGON_KOBOLD( Kind.MID, Skill.SMS_DRAGON_KOBOLD_1, Skill.SMS_DRAGON_KOBOLD_2, Skill.SMS_DRAGON_KOBOLD_3, Skill.SMS_DRAGON_KOBOLD_4, Skill.SMS_DRAGON_KOBOLD_5 ),
		SM_SILVER_WOLF( Kind.MELEE, Skill.SMS_SILVER_WOLF_1, Skill.SMS_SILVER_WOLF_2, Skill.SMS_SILVER_WOLF_3, Skill.SMS_SILVER_WOLF_4, Skill.SMS_SILVER_WOLF_5 ),
		SM_FENRIR( Kind.MELEE, Skill.SMS_FENRIR_1, Skill.SMS_FENRIR_2, Skill.SMS_FENRIR_3, Skill.SMS_FENRIR_4, Skill.SMS_FENRIR_5 ),
		SM_IRON_TURTLE( Kind.MELEE, Skill.SMS_IRON_TURTLE_1, Skill.SMS_IRON_TURTLE_2, Skill.SMS_IRON_TURTLE_3, Skill.SMS_IRON_TURTLE_4, Skill.SMS_IRON_TURTLE_5 ),
		SM_MOUNTAIN_TURTLE( Kind.MELEE, Skill.SMS_MOUNTAIN_TURTLE_1, Skill.SMS_MOUNTAIN_TURTLE_2, Skill.SMS_MOUNTAIN_TURTLE_3, Skill.SMS_MOUNTAIN_TURTLE_4, Skill.SMS_MOUNTAIN_TURTLE_5 ),
		SM_TREANT( Kind.MELEE, Skill.SMS_TREANT_1, Skill.SMS_TREANT_2, Skill.SMS_TREANT_3, Skill.SMS_TREANT_4, Skill.SMS_TREANT_5 ),
		SM_ELDER_TREANT( Kind.MELEE, Skill.SMS_ELDER_TREANT_1, Skill.SMS_ELDER_TREANT_2, Skill.SMS_ELDER_TREANT_3, Skill.SMS_ELDER_TREANT_4, Skill.SMS_ELDER_TREANT_5 ),
		SM_FROG_COMMANDER( Kind.MELEE, Skill.SMS_FROG_COMMANDER_1, Skill.SMS_FROG_COMMANDER_2, Skill.SMS_FROG_COMMANDER_3, Skill.SMS_FROG_COMMANDER_4, Skill.SMS_FROG_COMMANDER_5 ),
		SM_FROG_KING( Kind.MID, Skill.SMS_FROG_KING_1, Skill.SMS_FROG_KING_2, Skill.SMS_FROG_KING_3, Skill.SMS_FROG_KING_4, Skill.SMS_FROG_KING_5 ),
		SM_VENOM_COCKATRICE( Kind.MELEE, Skill.SMS_VENOM_COCKATRICE_1, Skill.SMS_VENOM_COCKATRICE_2, Skill.SMS_VENOM_COCKATRICE_3, Skill.SMS_VENOM_COCKATRICE_4, Skill.SMS_VENOM_COCKATRICE_5 ),
		SM_BASILISK( Kind.MID, Skill.SMS_BASILISK_1, Skill.SMS_BASILISK_2, Skill.SMS_BASILISK_3, Skill.SMS_BASILISK_4, Skill.SMS_BASILISK_5 ),
		GENERIC_MELEE( Kind.MELEE, Skill.GEN_M_SMASH, Skill.GEN_M_GRIT, Skill.GEN_M_TOUGH ),
		GENERIC_RANGED( Kind.RANGED, Skill.GEN_R_AIM, Skill.GEN_R_HARASS, Skill.GEN_R_GUARD ),
		GENERIC_SPECIAL( Kind.SPECIAL, Skill.GEN_S_CONFUSE, Skill.GEN_S_MEND, Skill.GEN_S_DODGE );

		public final Kind kind;
		public final Skill[] uniques;
		Species( Kind kind, Skill... uniques ){
			this.kind = kind; this.uniques = uniques;
		}
	}

	// ───────────────────────── 고유 액티브 기술 ─────────────────────────

	//테이머가 동료 창에서 직접 쓰게 하는 종마다 하나뿐인 기술 (영웅 1턴, 동료마다 재사용 대기)
	public enum ActKind {
		STRIKE,  //노리는 적 하나에게 강한 일격 (+나쁜 효과)
		NOVA,    //동료 둘레 r칸의 적 모두 (+나쁜 효과)
		BLAST,   //노리는 적 둘레 1칸 폭발
		LINE,    //노리는 적 쪽으로 꿰뚫는 광선
		LEAP,    //r칸 안의 적에게 뛰어들어 일격
		PULL,    //적을 끌어와 일격
		GUARD,   //자신과 테이머에게 보호막, 적의 공격을 끌어옴
		HEAL,    //테이머와 나와 있는 동료 모두 회복
		RAGE,    //잠시 공격·이동이 빨라짐 (warcry면 테이머·동료 모두)
		STEALTH, //모습을 감추고 다음 공격이 강해짐
		SWARM    //동족을 불러냄
	}

	public enum Active {
		RAT( ActKind.SWARM, 0, 0, null, 0, 56, 0xB49A7A ),
		SNAKE( ActKind.STRIKE, 1.5f, 0, Poison.class, 0, 38, 0x80E060 ),
		GNOLL( ActKind.STRIKE, 1.35f, 0, Cripple.class, 4, 38, 0xD8B070 ),
		CRAB( ActKind.STRIKE, 1.65f, 0, Paralysis.class, 2, 44, 0xF07050 ),
		SLIME( ActKind.NOVA, 0.75f, 2, Ooze.class, 0, 44, 0x60D070 ),
		GIANT_SLIME( ActKind.NOVA, 1.2f, 2, Paralysis.class, 2, 50, 0x40C060 ),
		SKELETON( ActKind.NOVA, 1.35f, 1, Weakness.class, 5, 50, 0xE8E8E0 ),
		THIEF( ActKind.STEALTH, 0, 5, null, 0, 50, 0x9090A0 ),
		DM100( ActKind.LINE, 1.12f, 6, Paralysis.class, 1, 44, 0x80D0FF ),
		GUARD( ActKind.PULL, 0.98f, 5, Cripple.class, 4, 38, 0xE0B060 ),
		BAT( ActKind.LEAP, 1.35f, 5, null, 0, 38, 0x9070B0 ),
		BRUTE( ActKind.RAGE, 0, 8, null, 0, 62, 0xE05030 ),
		SHAMAN( ActKind.STRIKE, 1.5f, 0, Vulnerable.class, 4, 38, 0xE0A060 ),
		SPINNER( ActKind.NOVA, 0.38f, 2, Roots.class, 4, 50, 0xE8E8F0 ),
		DM200( ActKind.NOVA, 0.6f, 2, Poison.class, 0, 50, 0xA0A8B8 ),
		ELEMENTAL( ActKind.NOVA, 1.12f, 2, Burning.class, 0, 50, 0xFF9040 ),
		MONK( ActKind.STRIKE, 1.8f, 0, Vertigo.class, 3, 44, 0xF0D090 ),
		WARLOCK( ActKind.STRIKE, 1.2f, 0, Hex.class, 6, 38, 0xB060F0 ),
		GOLEM( ActKind.NOVA, 1.5f, 1, Paralysis.class, 2, 56, 0xE0C090 ),
		SUCCUBUS( ActKind.STRIKE, 0.75f, 0, Charm.class, 5, 50, 0xFF70B0 ),
		EYE( ActKind.LINE, 1.12f, 8, null, 0, 56, 0xFF6060 ),
		SCORPIO( ActKind.STRIKE, 1.35f, 0, Cripple.class, 4, 38, 0xC080FF ),
		RIPPER( ActKind.LEAP, 1.65f, 5, Bleeding.class, 0, 44, 0xE03030 ),
		GNOLL_SCOUT( ActKind.LEAP, 1.35f, 6, Cripple.class, 3, 38, 0xC0D0A0 ),
		JAVELINEER( ActKind.LINE, 1.2f, 7, Bleeding.class, 0, 44, 0xD0B080 ),
		SCRAP_GNOLL( ActKind.BLAST, 1.12f, 1, Burning.class, 0, 50, 0xFFA030 ),
		CENTURION( ActKind.RAGE, 0, 6, null, 1, 75, 0xD0A040 ),
		KNIGHT( ActKind.LEAP, 1.5f, 5, Paralysis.class, 1, 44, 0xC0C8E0 ),
		BRIDE( ActKind.STRIKE, 1.2f, 0, null, 0, 44, 0xE03060 ),
		STATUE( ActKind.GUARD, 0.21f, 6, null, 0, 56, 0xC0C0B0 ),
		MIMIC( ActKind.STRIKE, 1.88f, 0, null, 0, 50, 0xE0A040 ),
		WRAITH( ActKind.NOVA, 0, 3, Terror.class, 5, 56, 0xD0D0F0 ),
		PIRANHA( ActKind.STRIKE, 1.65f, 0, Bleeding.class, 0, 38, 0xF08060 ),
		CRYSTAL_GUARDIAN( ActKind.GUARD, 0.24f, 6, null, 0, 56, 0x60D0E0 ),
		CRYSTAL_WISP( ActKind.LINE, 1.05f, 7, Blindness.class, 3, 44, 0xF0F0FF ),
		GNOLL_GUARD( ActKind.NOVA, 1.12f, 1, Cripple.class, 3, 44, 0xC0A060 ),
		GNOLL_SAPPER( ActKind.BLAST, 1.12f, 1, Cripple.class, 4, 50, 0xA08870 ),
		//── 4성 이상 소환수의 고유기 (덧효과·이펙트는 summons/SummonSignature)
		SM_MONOLITH_GOLEM( ActKind.NOVA, 1.3f, 2, Paralysis.class, 1, 54, 0x90F4FF ),
		SM_MINOTAUR( ActKind.LEAP, 1.65f, 5, Paralysis.class, 1, 46, 0xFFB454 ),
		SM_HARPY( ActKind.NOVA, 1.05f, 2, Bleeding.class, 0, 46, 0xFFD0A8 ),
		SM_SIREN( ActKind.NOVA, 0.8f, 3, Charm.class, 4, 54, 0xC4A8FC ),
		SM_MERMAID( ActKind.HEAL, 0.15f, 0, null, 0, 56, 0x9CE8FC ),
		SM_GRIFFIN( ActKind.LEAP, 1.7f, 6, Paralysis.class, 1, 46, 0xFFE08C ),
		SM_UNICORN( ActKind.HEAL, 0.15f, 0, null, 0, 56, 0xFF9CD4 ),
		SM_DULLAHAN( ActKind.STRIKE, 1.85f, 0, Terror.class, 4, 46, 0x88FCD0 ),
		SM_SLIME_KING( ActKind.NOVA, 1.2f, 2, Cripple.class, 3, 50, 0x7CF080 ),
		SM_GLACIER_SLIME( ActKind.NOVA, 1.05f, 2, Roots.class, 2, 52, 0xB8ECFF ),
		SM_VOLCANO_SLIME( ActKind.BLAST, 1.3f, 1, Burning.class, 0, 50, 0xFFC048 ),
		SM_ABYSS_SLIME( ActKind.PULL, 1.5f, 5, Weakness.class, 6, 46, 0xE07CF4 ),
		SM_GOBLIN_KING( ActKind.BLAST, 1.25f, 1, Burning.class, 0, 50, 0xB0FF74 ),
		SM_EARTH_LORD( ActKind.NOVA, 1.3f, 2, Paralysis.class, 1, 54, 0xFFB83C ),
		SM_FAIRY_QUEEN( ActKind.HEAL, 0.15f, 0, null, 0, 56, 0xFFD0E8 ),
		SM_MOON_RABBIT( ActKind.LEAP, 1.6f, 6, Blindness.class, 3, 44, 0xC8D8FF ),
		SM_MUSH_LORD( ActKind.NOVA, 0.75f, 3, Poison.class, 0, 50, 0xD45CB4 ),
		SM_AURORA_FLY( ActKind.LINE, 1.2f, 8, Blindness.class, 4, 44, 0x54E8B4 ),
		SM_DRAGON_KOBOLD( ActKind.LINE, 1.25f, 5, Burning.class, 0, 46, 0xFFC850 ),
		SM_FENRIR( ActKind.RAGE, 0, 8, null, 1, 64, 0xC4F0FF ),
		SM_MOUNTAIN_TURTLE( ActKind.GUARD, 0.22f, 6, null, 0, 56, 0xCCE078 ),
		SM_ELDER_TREANT( ActKind.NOVA, 0.85f, 3, Roots.class, 3, 52, 0xBCE468 ),
		SM_FROG_KING( ActKind.PULL, 1.6f, 5, Cripple.class, 4, 44, 0xFFB8D0 ),
		SM_BASILISK( ActKind.STRIKE, 1.35f, 0, Paralysis.class, 3, 54, 0xD8E070 ),
		SM_ASTREA( ActKind.LINE, 1.45f, 6, null, 0, 46, 0xD8ECFF ),
		SM_LUNARIS( ActKind.BLAST, 1.45f, 1, Blindness.class, 3, 48, 0xD4C0FF ),
		SM_ELYSIA( ActKind.HEAL, 0.2f, 0, null, 0, 58, 0xFFF0B0 ),
		SM_GARON( ActKind.STRIKE, 2.1f, 0, Vulnerable.class, 5, 48, 0xFFB068 ),
		SM_SILPHINA( ActKind.LINE, 1.35f, 8, Bleeding.class, 0, 44, 0xC0FCA0 ),
		SM_BARKAN( ActKind.GUARD, 0.26f, 7, null, 0, 58, 0xD4E0FC ),
		SM_KAEL( ActKind.LEAP, 1.8f, 6, Bleeding.class, 0, 46, 0xFF5C78 ),
		SM_FREYA( ActKind.NOVA, 1.15f, 3, Roots.class, 2, 54, 0xD0F4FF ),
		GENERIC_MELEE( ActKind.STRIKE, 1.5f, 0, null, 0, 38, 0xE0A070 ),
		GENERIC_RANGED( ActKind.STRIKE, 1.5f, 0, null, 0, 38, 0xE0E080 ),
		GENERIC_SPECIAL( ActKind.HEAL, 0.14f, 0, null, 0, 56, 0x70F070 );

		public final ActKind kind;
		public final float mult;   //피해 배율 (GUARD: 보호막 비율, HEAL: 회복 비율)
		public final int range;    //범위·사거리 (RAGE·STEALTH: 지속 턴)
		public final Class<? extends Buff> buff;
		public final int dur;      //나쁜 효과 지속 (RAGE: 1이면 함께 싸우는 모두)
		public final int cd;
		public final int color;

		Active( ActKind kind, float mult, int range, Class<? extends Buff> buff, int dur, int cd, int color ){
			this.kind = kind; this.mult = mult; this.range = range; this.buff = buff; this.dur = dur; this.cd = cd; this.color = color;
		}

		public String title(){
			return Messages.get( TamerPartner.class, "act_" + name().toLowerCase( java.util.Locale.ENGLISH ) );
		}

		public String desc(){
			String bn = buff == null ? "" : Messages.get( buff, "name" );
			String body = Messages.get( TamerPartner.class, "actdesc_" + name().toLowerCase( java.util.Locale.ENGLISH ) );
			String rule;
			switch (kind){
				case STRIKE: case BLAST: case LEAP: case PULL: case LINE: case NOVA:
					rule = mult > 0 ? Messages.get( TamerPartner.class, "actrule_dmg", Math.round( mult * 100 ) ) : "";
					if (buff != null) rule += (rule.isEmpty() ? "" : " ") + Messages.get( TamerPartner.class, "actrule_buff", bn );
					break;
				case GUARD: rule = Messages.get( TamerPartner.class, "actrule_guard", Math.round( mult * 100 ) ); break;
				case HEAL: rule = Messages.get( TamerPartner.class, "actrule_heal", Math.round( mult * 100 ) ); break;
				case RAGE: case STEALTH: rule = Messages.get( TamerPartner.class, "actrule_turns", range ); break;
				default: rule = ""; break;
			}
			if (name().startsWith( "SM_" )){
				String ex = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.valueOf( name().substring( 3 ) ).extraDesc();
				if (!ex.isEmpty()) rule += (rule.isEmpty() ? "" : "\n") + ex;
			}
			return body + (rule.isEmpty() ? "" : "\n" + rule) + "\n" + Messages.get( TamerPartner.class, "actrule_cd", cd );
		}
	}

	public static Active activeOf( Mob m ){
		Species sp = speciesOf( m );
		try {
			return Active.valueOf( sp.name() );
		} catch (Exception e){
			//소환수 등 고유기가 따로 없는 종은 계통의 기본 고유기
			switch (sp.kind){
				case RANGED: case MID: return Active.GENERIC_RANGED;
				case SPECIAL: return Active.GENERIC_SPECIAL;
				default: return Active.GENERIC_MELEE;
			}
		}
	}

	//몬스터 → 종 (희귀 변종·수정 광맥 변종은 원래 몬스터를 물려받아 같은 종)
	public static Species speciesOf( Mob m ){
		if (m == null) return Species.GENERIC_MELEE;
		//모드: 소환사의 소환수는 근접·원거리·지원형 일반 기술
		if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob)
			return ((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob) m).species();
		if (m instanceof Statue) return Species.STATUE;
		if (m instanceof Mimic) return Species.MIMIC;
		if (m instanceof Wraith) return Species.WRAITH;
		if (m instanceof Piranha) return Species.PIRANHA;
		if (m instanceof CrystalGuardian) return Species.CRYSTAL_GUARDIAN;
		if (m instanceof CrystalWisp) return Species.CRYSTAL_WISP;
		if (m instanceof GnollGuard) return Species.GNOLL_GUARD;
		if (m instanceof GnollSapper) return Species.GNOLL_SAPPER;
		if (m instanceof GnollTrickster || m instanceof EvolvedMobs.GnollArcher) return Species.JAVELINEER;
		if (m instanceof Rat) return Species.RAT;
		if (m instanceof Snake) return Species.SNAKE;
		if (m instanceof GnollScout) return Species.GNOLL_SCOUT;
		if (m instanceof GnollJavelineer) return Species.JAVELINEER;
		if (m instanceof ScrapGnoll) return Species.SCRAP_GNOLL;
		if (m instanceof GnollCenturion) return Species.CENTURION;
		if (m instanceof Gnoll) return Species.GNOLL;
		if (m instanceof Crab) return Species.CRAB;
		if (m instanceof GiantSlime) return Species.GIANT_SLIME;
		if (m instanceof Slime) return Species.SLIME;
		if (m instanceof Skeleton) return Species.SKELETON;
		if (m instanceof Thief) return Species.THIEF;
		if (m instanceof DM100) return Species.DM100;
		if (m instanceof Guard) return Species.GUARD;
		if (m instanceof Bat) return Species.BAT;
		if (m instanceof Brute) return Species.BRUTE;
		if (m instanceof Shaman) return Species.SHAMAN;
		if (m instanceof Spinner) return Species.SPINNER;
		if (m instanceof DM200) return Species.DM200;
		if (m instanceof Elemental) return Species.ELEMENTAL;
		if (m instanceof Monk) return Species.MONK;
		if (m instanceof Warlock) return Species.WARLOCK;
		if (m instanceof Golem) return Species.GOLEM;
		if (m instanceof Succubus) return Species.SUCCUBUS;
		if (m instanceof Eye) return Species.EYE;
		if (m instanceof Scorpio) return Species.SCORPIO;
		if (m instanceof RipperDemon) return Species.RIPPER;
		if (m instanceof CastleKnight) return Species.KNIGHT;
		if (m instanceof VampireBride) return Species.BRIDE;
		//모르는 몬스터: 원거리 공격(canAttack)을 따로 정한 몬스터는 원거리형, 나머지는 근접형
		Species cached = GENERIC_CACHE.get( m.getClass() );
		if (cached != null) return cached;
		Species out = Species.GENERIC_MELEE;
		for (Class<?> c = m.getClass(); c != null && c != Mob.class; c = c.getSuperclass()){
			try {
				c.getDeclaredMethod( "canAttack", Char.class );
				out = Species.GENERIC_RANGED;
				break;
			} catch (NoSuchMethodException ignored){}
		}
		GENERIC_CACHE.put( m.getClass(), out );
		return out;
	}
	private static final HashMap<Class<?>, Species> GENERIC_CACHE = new HashMap<>();

	public static Kind kindOf( Mob m ){
		return speciesOf( m ).kind;
	}

	//이 동료가 배울 수 있는 기술: 유형의 일반 기술 + 그 종의 고유 기술 3개
	public static ArrayList<Skill> learnable( Mob m ){
		ArrayList<Skill> out = new ArrayList<>();
		Species sp = speciesOf( m );
		Collections.addAll( out, sp.uniques );
		if (isSummonSpecies( sp )){
			Skill[] pool = SUMMON_POOL.get( sp.kind );
			if (pool != null) Collections.addAll( out, pool );
		} else {
			out.addAll( Skill.pool( kindOf( m ) ) );
		}
		return out;
	}

	public static int learnLevel( Mob m, Skill s ){
		if (!s.unique) return s.minLevel;
		Skill[] u = speciesOf( m ).uniques;
		int[] lv = u.length >= 5 ? UNIQUE_LEVEL5 : UNIQUE_LEVEL;
		for (int i = 0; i < u.length; i++) if (u[i] == s) return lv[Math.min( i, lv.length - 1 )];
		return 99;
	}

	public static int learnCost( Mob m, Skill s ){
		if (!s.unique) return s.cost;
		Skill[] u = speciesOf( m ).uniques;
		int[] c = u.length >= 5 ? UNIQUE_COST5 : UNIQUE_COST;
		for (int i = 0; i < u.length; i++) if (u[i] == s) return c[Math.min( i, c.length - 1 )];
		return 99;
	}

	//희귀 몬스터 → 전용 기술
	private static final HashMap<Class<? extends Mob>, Skill> EXCLUSIVE = new HashMap<>();
	static {
		EXCLUSIVE.put( Albino.class, Skill.BLOOD_FANG );
		EXCLUSIVE.put( GnollExile.class, Skill.EXILE_WILL );
		EXCLUSIVE.put( HermitCrab.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( CausticSlime.class, Skill.ACID_BODY );
		EXCLUSIVE.put( Bandit.class, Skill.SHADOW_HAND );
		EXCLUSIVE.put( ArmoredBrute.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( CrystalVeinMobs.CrystalArmoredBrute.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( DM201.class, Skill.CORRODE );
		EXCLUSIVE.put( CrystalVeinMobs.CrystalDM201.class, Skill.CORRODE );
		EXCLUSIVE.put( Senior.class, Skill.FLURRY );
		EXCLUSIVE.put( Elemental.ChaosElemental.class, Skill.CHAOS_TOUCH );
		EXCLUSIVE.put( Acidic.class, Skill.ACID_BODY );
		EXCLUSIVE.put( VampireBride.class, Skill.BLOOD_KISS );
		EXCLUSIVE.put( GnollCenturion.class, Skill.COMMAND );
	}

	//잡을 수 없는 몬스터 (나뉘거나, 숨어 있거나, 동료를 깨우거나 부르는 몬스터)
	private static final Class<?>[] UNTAMABLE = { com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify.TransmogRat.class,   //쥐로 변한 적은 원래 모습을 품고 있어 새로 만들 수 없음
			Swarm.class, Bee.class, Necromancer.class, Ghoul.class, GhoulGnoll.class, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight.class };

	//경험치를 주지 않거나 퀘스트·특수 몬스터라 평소 규칙에선 빠지지만 잡을 수 있는 몬스터
	//(석상·미믹·망령·피라냐, 움직이지 않던 DM-201, 퀘스트 몬스터. 보스와 움직일 수 없는 퀘스트 몬스터는 제외)
	private static final Class<?>[] SPECIAL_TAMABLE = { Statue.class, Mimic.class, Wraith.class, Piranha.class, DM201.class,
			FetidRat.class, GnollTrickster.class, GreatCrab.class, Elemental.NewbornFireElemental.class,
			CrystalWisp.class, CrystalGuardian.class, GnollGuard.class, GnollSapper.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultSkeleton.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultDM100.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultShaman.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultDM200.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultGolem.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultElemental.Fire.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultElemental.Frost.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultElemental.Shock.class };

	static boolean special( Mob m ){
		for (Class<?> c : SPECIAL_TAMABLE) if (c.isInstance( m )) return true;
		return false;
	}

	//경험치가 0이라도 동료가 경험치를 얻는 몬스터 (어느 층에나 나오는 석상·미믹·망령·피라냐)
	static boolean universal( Mob m ){
		return m instanceof Statue || m instanceof Mimic || m instanceof Wraith || m instanceof Piranha;
	}

	//퀘스트 몬스터가 원래 나오는 깊이
	private static final HashMap<Class<?>, Integer> QUEST_NATIVE = new HashMap<>();
	static {
		QUEST_NATIVE.put( FetidRat.class, 3 );
		QUEST_NATIVE.put( GnollTrickster.class, 3 );
		QUEST_NATIVE.put( GreatCrab.class, 3 );
		QUEST_NATIVE.put( Elemental.NewbornFireElemental.class, 8 );
		QUEST_NATIVE.put( CrystalWisp.class, 12 );
		QUEST_NATIVE.put( CrystalGuardian.class, 12 );
		QUEST_NATIVE.put( GnollGuard.class, 12 );
		QUEST_NATIVE.put( GnollSapper.class, 12 );
	}

	public static boolean tamable( Mob m ){
		if (m == null || m.alignment != Char.Alignment.ENEMY) return false;
		if (Char.hasProp( m, Char.Property.BOSS )) return false;
		if (special( m )) return true;
		if (Char.hasProp( m, Char.Property.MINIBOSS )
				|| Char.hasProp( m, Char.Property.BOSS_MINION ) || Char.hasProp( m, Char.Property.IMMOVABLE )) return false;
		if (m.EXP <= 0 || m.maxLvl <= 0) return false;
		for (Class<?> c : UNTAMABLE) if (c.isInstance( m )) return false;
		return true;
	}

	public static boolean isRare( Class<?> cls ){
		return EXCLUSIVE.containsKey( cls );
	}

	// ───────────────────────── 능력치 ─────────────────────────

	//레벨(=깊이)별 몬스터의 평균 체력·피해 곡선 (원작 몬스터 수치에 맞춤)
	static float hpCurve( float d ){ return 6f + 3.5f * d + 0.1f * d * d; }
	static float dmgCurve( float d ){ return 2f + 1.25f * d; }

	//그 몬스터가 원래 나오는 깊이 (원작 등장 순서, 없으면 경험치 상한으로 어림)
	@SuppressWarnings("unchecked")
	public static int nativeLevel( Mob m ){
		Integer q = QUEST_NATIVE.get( m.getClass() );
		if (q != null) return q;
		//석상·피라냐는 생길 때의 깊이로 능력치가 정해짐
		if (m instanceof Statue || m instanceof Piranha) return Math.max( 1, Math.min( 26, Dungeon.depth ) );
		int d = 0;
		//변종(수정 광맥·퀘스트 변종 등)은 원래 몬스터의 깊이를 따름
		for (Class<?> c = m.getClass(); d <= 0 && c != null && c != Mob.class && Mob.class.isAssignableFrom( c ); c = c.getSuperclass()){
			d = MobSpawner.firstDepth( (Class<? extends Mob>) c );
		}
		if (d <= 0) d = m.maxLvl - 4;
		return Math.max( 1, Math.min( 26, d ) );
	}

	//층이 깊을수록 높은 레벨 (같은 층에서도 한두 레벨 차이)
	public static int wildLevel( int depth ){
		return Math.max( 1, Math.min( MAX_LEVEL, depth + Random.IntRange( -1, 1 ) ) );
	}

	//동료 레벨 상한: 테이머 레벨 +2 (최대 30)
	public static final int CAP_OVER_TAMER = 2;
	public static int levelCap(){
		int hl = Dungeon.hero == null ? MAX_LEVEL : Dungeon.hero.lvl;
		return Math.max( 1, Math.min( MAX_LEVEL, hl + CAP_OVER_TAMER ) );
	}

	//다음 레벨까지 경험치 (테이머 5+5L 보다 훨씬 적음)
	public static int expToLevel( int level ){
		return 3 + 3 * level;
	}

	//기술 칸: 처음 2칸, 레벨 8·15·22에 1칸씩 (최대 5칸)
	public static int skillSlots( int level ){
		return 2 + (level >= 8 ? 1 : 0) + (level >= 15 ? 1 : 0) + (level >= 22 ? 1 : 0);
	}

	// ───────────────────────── 동료의 유대 (동료 몬스터에 붙음) ─────────────────────────

	//쉬고 있는 키 큰 동료가 영웅 바로 앞 칸을 막고 있으면 비켜설 칸 (없으면 -1): 영웅의 옆 → 비스듬한 앞
	public static int stepAside( Mob m ){
		if (Dungeon.hero == null || m.sprite == null || m.sprite.bodyHeight() <= com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.SIZE + 6) return -1;
		int w = Dungeon.level.width();
		if (m.pos != Dungeon.hero.pos + w || m.rooted) return -1;
		for (int c : new int[]{ m.pos - w + 1, m.pos - w - 1, m.pos + 1, m.pos - 1 }){
			if (!Dungeon.level.insideMap( c ) || !Dungeon.level.adjacent( m.pos, c )) continue;
			if (!Dungeon.level.passable[c] || Dungeon.level.avoid[c] || Actor.findChar( c ) != null) continue;
			if (Char.hasProp( m, Char.Property.LARGE ) && !Dungeon.level.openSpace[c]) continue;
			if (Dungeon.level.plants.get( c ) != null || Dungeon.level.map[c] == com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.DOOR
					|| Dungeon.level.map[c] == com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.HIGH_GRASS) continue;
			return c;
		}
		return -1;
	}

	public static class Bond extends Buff {

		{
			type = buffType.POSITIVE;
			revivePersists = true;
		}

		public int uid;
		public int level = 1, exp = 0, tp = 0;
		//모드: 어나더 테이머 '소환사'의 소환수 별 (1~5성, 0 = 잡은 동료). 별에 따라 능력치가 오름 (items/summoner/Summoning)
		public int stars = 0;
		static final float[] STAR_HP  = { 1f, 1f, 1.1f, 1.2f, 1.32f, 1.45f };   //12-22 너프 (예전 1.25·1.6·2.05·2.6)
		public static final float SUMMON_HP = 0.7f;
		public static final float SUMMON_HP_FLOOR = 0.9f;
		public static final float SUMMON_DMG = 0.4f;   //12-22 아침: 마법서 +10 원거리 200~300 → 약 70~90
		static final float[] STAR_DMG = { 1f, 1f, 1.06f, 1.13f, 1.21f, 1.3f };   //12-22 너프 (예전 1.2·1.45·1.75·2.1)
		int starStep(){ return Math.max( 0, Math.min( 5, stars ) - 1 ); }
		public int nativeLvl = 1, baseHT = 10;
		public ArrayList<Skill> skills = new ArrayList<>();
		public Skill exclusive = null;

		//기술별 재사용 대기 (턴)
		final HashMap<Skill, Integer> cds = new HashMap<>();
		int regen;
		//삼키기: 쓰러뜨린 적으로 늘린 최대 체력 / 불사(층마다 한 번)를 쓴 층
		public int devoured;
		int lastStandDepth = -1;
		//지휘관의 지시: 이동(그 자리 지키기)·방어(테이머 곁)·공격 대상
		public int order = ORDER_NONE, orderPos = -1, focusId = -1;
		//계약의 인장: 자리로 가는 중(적을 무시함) / 길이 막혀 못 움직인 횟수
		public boolean postMoving;
		public int postStuck;

		public void clearOrder(){
			order = ORDER_NONE; orderPos = -1; focusId = -1;
			postMoving = false; postStuck = 0;
		}
		//층을 옮기거나 소환서·캡슐로 돌아갈 때: 옛 자리·적을 가리키는 지시만 풂 (테이머 곁 지키기는 이어짐)
		public void leaveFloor(){
			if (order == ORDER_GUARD) focusId = -1;
			else clearOrder();
		}
		public void followOrder(){
			clearOrder();
			Mob m = (Mob) target;
			m.aggro( null );
			m.state = m.WANDERING;
		}
		public void postOrder( int cell ){
			followOrder();
			order = ORDER_POST; orderPos = cell;
			postMoving = true;
		}
		public void attackOrder( Char ch ){
			clearOrder();
			focusId = ch.id();
			((Mob) target).aggro( ch );
		}
		//역습의 극의: 공격을 피하면 다음 공격이 강해짐
		boolean counter;

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				if (target instanceof Mob){
					Mob m = (Mob) target;
					m.WANDERING = m.partnerFollowing();
					if (m.state != m.SLEEPING && m.state != m.HUNTING && m.state != m.FLEEING) m.state = m.WANDERING;
					m.alignment = Char.Alignment.ALLY;
					m.intelligentAlly = true;
					m.EXP = 0;
					m.lootChance = 0;
				}
				return true;
			}
			return false;
		}

		public boolean has( Skill s ){
			return exclusive == s || skills.contains( s ) || (s.exclusive && innate() == s);
		}

		//진화한 모습이 타고난 전용 능력 (없으면 null). 희귀 개체의 전용 기술(exclusive)과 따로 지님
		public Skill innate(){
			return target == null ? null : EvolvedTraits.of( target.getClass() );
		}

		//★이 붙는 기술들: 희귀 개체의 전용 기술 + 진화로 타고난 능력
		public ArrayList<Skill> stars(){
			ArrayList<Skill> out = new ArrayList<>();
			if (exclusive != null) out.add( exclusive );
			Skill in = innate();
			if (in != null && in != exclusive) out.add( in );
			return out;
		}

		//진화 능력이 쓰는 셈 (저장하지 않음): 몇 번째 공격·전하·이동 직후, 마지막 자리, 이번 턴에 공격했는지
		int evCount, evPos = -1;
		boolean evActed;

		static int talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent t ){
			return Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( t );
		}

		public Kind kind(){
			return target instanceof Mob ? kindOf( (Mob) target ) : Kind.MELEE;
		}

		//이 틀을 쓰는 기술의 수치 합 (같은 틀 기술이 여럿이면 더함)
		float sum( Tpl t, boolean useB ){
			float v = 0;
			for (Skill s : skills) if (s.tpl == t) v += useB ? s.b : s.a;
			return v;
		}

		float statSum( Tpl t ){
			float v = 0;
			for (Skill s : skills) if (s.tpl == t) v += s.a + (s.b > 0 ? level / s.b : 0);
			return v;
		}

		//재사용 대기 (동료 표시줄·창에서 어둡게 그림). 0이면 준비됨
		public int cooldown( Skill s ){
			Integer c = cds.get( s );
			return c == null ? 0 : c;
		}
		public static int maxCooldown( Skill s ){
			return s.cd;
		}
		public boolean ready( Skill s ){ return cooldown( s ) <= 0; }
		void use( Skill s ){ cds.put( s, s.cd ); }

		float capsuleBonus(){
			return TamingCapsule.powerBonus();
		}
		//기술 피해 배율: 소환수는 SUMMON_DMG 를 함께 곱함
		float skillBonus(){
			return capsuleBonus() * (target instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob ? 0.6f : 1f);
		}

		// ── 장비 보너스: 석상이 들고 있던 무기·갑옷이 동료의 능력치를 더 올림
		//무기: 공격력 +(3×티어 + 6×강화)%, 명중 +(티어 + 2×강화) / 갑옷: 방어 +(티어 + 강화), 회피 +강화
		public com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon gearWeapon(){
			return target instanceof Statue ? ((Statue) target).weapon : null;
		}
		public com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor gearArmor(){
			return target instanceof ArmoredStatue ? ((ArmoredStatue) target).armor : null;
		}
		public int gearDmgPct(){
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon w = gearWeapon();
			if (w == null) return 0;
			int tier = w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon ? ((com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon) w).tier : 1;
			return 3 * tier + 6 * Math.max( 0, w.level() );
		}
		public int gearAcc(){
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon w = gearWeapon();
			if (w == null) return 0;
			int tier = w instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon ? ((com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon) w).tier : 1;
			return tier + 2 * Math.max( 0, w.level() );
		}
		public int gearDR(){
			com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor a = gearArmor();
			return a == null ? 0 : a.tier + Math.max( 0, a.level() );
		}
		public int gearEva(){
			com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor a = gearArmor();
			return a == null ? 0 : Math.max( 0, a.level() );
		}

		// ── 레벨에 따른 성장 (유형마다 더 크는 능력치가 다름)
		//근접형: 체력 +1.5%/레벨·방어 +레벨/5, 원거리형: 공격력 +1.5%/레벨·명중 +레벨/4, 특수형: 체력·공격력 +0.8%/레벨·회피 +레벨/4
		float kindHP(){
			switch (kind()){
				case MELEE: return 1f + 0.015f * (level - 1);
				case SPECIAL: return 1f + 0.008f * (level - 1);
				default: return 1f;
			}
		}
		float kindDmg(){
			switch (kind()){
				case RANGED: return 1f + 0.015f * (level - 1);
				case SPECIAL: case MID: return 1f + 0.008f * (level - 1);
				default: return 1f;
			}
		}

		public int computeHT(){
			//소환사의 '에테르 육체'는 아래 summonHT에서 절반만 들어감 → 점수마다 실제 +4%
			float t = 1f + (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero ) ? 0.08f : 0.1f) * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.HARDY_PARTNERS );
			t += statSum( Tpl.STAT_HP );
			if (target instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob){
				return summonHT( (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob) target, t ) + devoured;
			}
			float raw = baseHT * hpCurve( level ) / hpCurve( nativeLvl ) * capsuleBonus() * t * kindHP() * STAR_HP[Math.max( 0, Math.min( 5, stars ) )];
			return Math.max( 4, Math.round( raw ) ) + devoured;
		}

		//소환수 최대 체력 (12-22 오전 4): 같은 레벨 영웅 기본 체력(20+5×(레벨-1))에 배율을 곱함
		//  배율 = 유형(원거리 0.9·특수 1.0·근접 1.1) × 종 체력 배율 × 별 → 0.9를 바닥으로, 넘는 몫은 절반만이고
		//  방어가 높을수록 더 깎임(×20/(20+최대 방어)), 1.3에서 멈춤. 체력 기술·특성과 소환서 강화는 절반만 반영, 모두 합쳐 1.5까지
		//  (30레벨 예: 원거리 약 160 · 특수 약 170 · 바르칸 약 190, 영웅 165)
		int summonHT( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob sm, float t ){
			float heroBase = 20 + 5 * (level - 1);
			float kindR = kind() == Kind.RANGED ? 0.9f : kind() == Kind.MELEE ? 1.1f : 1f;
			float mul = kindR * sm.hpMul * STAR_HP[Math.max( 0, Math.min( 5, stars ) )];
			int dr = sm.baseDR() + drBonus();
			float ex = Math.max( 0, mul - SUMMON_HP_FLOOR ) * 0.5f * 20f / (20f + dr);
			mul = Math.min( 1.3f, SUMMON_HP_FLOOR + ex );
			mul *= 1f + 0.5f * Math.max( 0, t - 1f );
			mul *= 1f + 0.5f * Math.max( 0, capsuleBonus() - 1f );
			mul = Math.min( 1.5f, mul );
			return Math.max( 4, Math.round( heroBase * mul ) );
		}

		public float dmgMul(){
			float f = dmgCurve( level ) / dmgCurve( nativeLvl ) * capsuleBonus() * kindDmg() * (1f + gearDmgPct() / 100f);
			f *= STAR_DMG[Math.max( 0, Math.min( 5, stars ) )];
			//소환수: 바탕 능력치가 1~5성 표에서 오고 원래 깊이가 낮아 레벨 배율이 너무 큼 → 깎음
			if (target instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob) f *= SUMMON_DMG;
			f *= 1f + 0.07f * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.FERAL_POWER );
			if (target != null && target.HP * 2 < target.HT) f *= 1f + sum( Tpl.LOW_HP_DMG, false );
			f *= 1f + sum( Tpl.STAT_DMG, false );
			if (has( Skill.COMMAND )) f *= 1.15f;
			//소환서 궁극기 '이차원 강림'
			if (target != null && target.buff( com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.Advent.class ) != null) f *= 1.5f;
			//광란·먹이 광란: 쓰러뜨릴 때마다 쌓임
			if (target != null){
				PartnerFrenzy fr = target.buff( PartnerFrenzy.class );
				if (fr != null) f *= 1f + fr.bonus();
			}
			return f;
		}

		public int accBonus(){
			int b = Math.round( 1.3f * (level - nativeLvl) );
			if (kind() == Kind.RANGED) b += level / 4;
			if (kind() == Kind.MID) b += level / 8;
			b += Math.round( statSum( Tpl.STAT_ACC ) );
			b += gearAcc();
			b += 2 * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.FERAL_POWER );
			b += starStep();
			return b;
		}

		public int evaBonus(){
			int b = Math.round( 1.1f * (level - nativeLvl) );
			if (kind() == Kind.SPECIAL) b += level / 4;
			b += Math.round( statSum( Tpl.STAT_EVA ) );
			b += gearEva();
			if (has( Skill.SHADOW_HAND )) b += 2 + level / 5;
			b += starStep();
			return b;
		}

		public int drBonus(){
			int b = Math.max( 0, Math.round( 0.5f * (level - nativeLvl) ) );
			if (kind() == Kind.MELEE) b += level / 5;
			if (kind() == Kind.MID) b += level / 10;
			b += Math.round( statSum( Tpl.STAT_DR ) );
			b += gearDR();
			b += starStep() / 2;
			return b;
		}

		//최대 체력이 바뀌면 잃은 체력만큼은 그대로 둠
		public void refreshHT(){
			if (target == null) return;
			int lost = target.HT - target.HP;
			target.HT = computeHT();
			target.HP = Math.max( target.HP > 0 ? 1 : 0, Math.min( target.HT, target.HT - lost ) );
		}

		//레벨이 오르기 전후 능력치 (레벨업 알림에 씀)
		int[] snapshot(){
			return new int[]{ target == null ? 0 : target.HT, Math.round( dmgMul() * 100 ), accBonus(), evaBonus(), drBonus() };
		}

		public void gainExp( int amount ){
			if (amount < 0 || level >= MAX_LEVEL) return;
			int cap = levelCap();
			//상한에 닿으면 경험치는 막대가 찰 때까지만 모이고, 테이머 레벨이 오르면 이어서 오름
			if (level >= cap){
				boolean wasFull = exp >= expToLevel( level );
				exp = Math.min( expToLevel( level ), exp + amount );
				if (!wasFull && exp >= expToLevel( level ) && target != null){
					GLog.w( Messages.get( TamerPartner.class, "level_capped", target.name(), cap ) );
				}
				return;
			}
			exp += amount;
			int[] before = snapshot();
			int from = level;
			while (level < cap && exp >= expToLevel( level )){
				exp -= expToLevel( level );
				level++;
				tp++;
				//훈련 교관 +2: 짝수 레벨마다 훈련 점수 1점 더
				if (talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.DRILL_MASTER ) >= 2 && level % drillStep() == 0) tp++;
			}
			if (level >= MAX_LEVEL) exp = 0;
			else if (level >= cap) exp = Math.min( exp, expToLevel( level ) );
			if (level > from) onLevelUp( from, before );
		}

		//훈련 교관 +2는 2레벨마다, 소환사의 '소환 훈련' +2는 4레벨마다
		static int drillStep(){
			return com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero ) ? 4 : 2;
		}

		//테이머 레벨이 올라 상한이 풀리면 모아 둔 경험치로 이어서 오름
		public void catchUp(){
			if (level < levelCap() && exp >= expToLevel( level )) gainExp( 0 );
		}

		//레벨을 바로 올림 (경험 물약을 던졌을 때). 상한까지만
		public void gainLevels( int n ){
			int from = level;
			int[] before = snapshot();
			int cap = levelCap();
			for (int i = 0; i < n && level < cap; i++){
				level++;
				tp++;
				if (talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.DRILL_MASTER ) >= 2 && level % drillStep() == 0) tp++;
			}
			if (level >= MAX_LEVEL) exp = 0;
			if (level > from) onLevelUp( from, before );
		}

		private void onLevelUp( int from, int[] before ){
			refreshHT();
			if (target != null) target.HP = Math.min( target.HT, target.HP + target.HT / 5 );
			int[] after = snapshot();
			if (target != null && target.sprite != null && target.sprite.parent != null){
				target.sprite.showStatus( CharSprite.POSITIVE, Messages.get( TamerPartner.class, "level_up_short", level ) );
				target.sprite.emitter().burst( Speck.factory( Speck.STAR ), 6 );
			}
			Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.6f, 1.3f );
			GLog.p( Messages.get( TamerPartner.class, "level_up", target == null ? "" : target.name(), level ) );
			GLog.i( Messages.get( TamerPartner.class, "level_gain", after[0] - before[0], after[1] - before[1], after[2] - before[2],
					after[3] - before[3], after[4] - before[4] ) );
			if (target instanceof Mob) com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.say( (Mob) target, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.LEVELUP );
			//새로 배울 수 있게 된 기술 알림
			if (target instanceof Mob){
				for (Skill s : learnable( (Mob) target )){
					int ll = learnLevel( (Mob) target, s );
					if (ll > from && ll <= level && !skills.contains( s )){
						GLog.p( Messages.get( TamerPartner.class, "new_skill", target.name(), s.title() ) );
					}
				}
			}
			if (skillSlots( level ) > skillSlots( from )) GLog.p( Messages.get( TamerPartner.class, "new_slot", skillSlots( level ) ) );
		}

		// ── 매 턴: 재사용 대기, 재생, 기술 자동 사용
		@Override
		public boolean act(){
			for (Skill s : cds.keySet().toArray( new Skill[0] )){
				int v = cds.get( s ) - 1;
				if (v <= 0) cds.remove( s ); else cds.put( s, v );
			}
			if (activeCd > 0) activeCd--;
			if (target instanceof Mob && target.isAlive() && target.HP > 0){
				Mob m = (Mob) target;
				//추방자의 결의·재생 기술
				int period = has( Skill.EXILE_WILL ) ? 2 : 0;
				for (Skill s : skills) if (s.tpl == Tpl.REGEN) period = period == 0 ? (int) s.a : Math.min( period, (int) s.a );
				if (period > 0 && target.HP < target.HT && ++regen >= period){
					regen = 0;
					target.HP = Math.min( target.HT, target.HP + 1 + target.HT / 50 );
				}
				//지시를 따름: 이동·방어 지시 중에는 쫓아가지 않음, 공격 지시 대상은 끝까지 노림
				//(인장으로 보낸 자리가 소환사 눈에 안 보이면 거기서는 알아서 싸움)
				if (order != ORDER_NONE && m.state == m.HUNTING
						&& !(order == ORDER_POST && !postMoving && !Dungeon.level.heroFOV[orderPos])) m.state = m.WANDERING;
				if (focusId >= 0){
					Actor fa = Actor.findById( focusId );
					if (fa instanceof Char && ((Char) fa).isAlive() && ((Char) fa).alignment == Char.Alignment.ENEMY){
						if (m.enemy != fa) m.aggro( (Char) fa );
					} else {
						focusId = -1;
					}
				}
				Char enemy = m.enemy;
				boolean fighting = (m.state == m.HUNTING || order != ORDER_NONE) && enemy != null && enemy.isAlive() && enemy.alignment == Char.Alignment.ENEMY;
				//산성 체액: 산성 점액이 묻지 않음
				if (has( Skill.ACID_BODY ) && target.buff( Ooze.class ) != null) target.buff( Ooze.class ).detach();
				//강철 가죽: 싸우는 중 10턴마다 4턴 동안 적의 공격을 끌어옴
				if (fighting && has( Skill.IRON_HIDE ) && ready( Skill.IRON_HIDE )){
					Buff.prolong( target, com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfAggression.Aggression.class, 4f );
					cds.put( Skill.IRON_HIDE, 10 );
					fx( m, "fx_skill", CharSprite.WARNING, Skill.IRON_HIDE.title() );
				}
				//파편 포격: 10턴마다 6칸 안의 적에게 금속 파편을 쏨
				if (fighting && has( Skill.CORRODE ) && ready( Skill.CORRODE ) && shoot( m, enemy )){
					cds.put( Skill.CORRODE, 10 );
				}
				EvolvedTraits.tick( this, m, enemy, fighting );
				for (Skill s : skills.toArray( new Skill[0] )){
					if (!ready( s )) continue;
					if (activate( m, s, enemy, fighting )){
						use( s );
						if (!flairs( s )) com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( m, s, enemy );
					}
				}
			}
			spend( TICK );
			return true;
		}

		//스스로 쓰는 기술. 썼으면 true
		private boolean activate( Mob m, Skill s, Char enemy, boolean fighting ){
			switch (s.tpl){
				case HEAL_SELF:
					if (target.HP < target.HT * s.a){
						heal( target, Math.round( target.HT * s.b ) );
						fx( m, "fx_recover", CharSprite.POSITIVE );
						if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 4 );
						return true;
					}
					return false;
				case HEAL_ALLY:
					if (Dungeon.hero.isAlive() && Dungeon.level.distance( m.pos, Dungeon.hero.pos ) <= 3
							&& (Dungeon.hero.HP < Dungeon.hero.HT * 0.7f || target.HP < target.HT * 0.7f)){
						heal( Dungeon.hero, Math.round( Dungeon.hero.HT * s.a ) );
						heal( target, Math.round( target.HT * s.a ) );
						if (Dungeon.hero.sprite != null) Dungeon.hero.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 3 );
						fx( m, "fx_mend", CharSprite.POSITIVE );
						return true;
					}
					return false;
				case BARRIER:
					if (fighting){
						Buff.affect( target, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( Math.max( 1, Math.round( target.HT * s.a ) ) );
						fx( m, "fx_barrier", CharSprite.POSITIVE );
						return true;
					}
					return false;
				case KNOCK:
					return false;   //준비되면 다음 근접 공격에 씀 (afterAttack 에서 재사용 대기를 걺)
				case BARRAGE:
					return false;   //준비되면 다음 원거리 공격에 씀
				case SHED:
					//허물 벗기: 위급하면 나쁜 상태를 벗고 회복
					if (target.HP < target.HT * s.a){
						for (Buff bf : target.buffs().toArray( new Buff[0] )){
							if (bf.type == Buff.buffType.NEGATIVE && !(bf instanceof com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff)) bf.detach();
						}
						heal( target, Math.round( target.HT * s.b ) );
						flair( m, s, true );
						return true;
					}
					return false;
				default:
					break;
			}
			if (!fighting) return false;
			switch (s.tpl){
				case SUMMON:
					return summon( m, s );
				case SHIELD_TAMER:
					if (Dungeon.hero.isAlive() && Dungeon.level.distance( m.pos, Dungeon.hero.pos ) <= 4){
						Buff.affect( Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( Math.max( 1, Math.round( Dungeon.hero.HT * s.a ) ) );
						flair( m, s, true );
						if (Dungeon.hero.sprite != null) burst( Dungeon.hero.sprite, s.tint, 6 );
						return true;
					}
					return false;
				case THORN_AURA: {
					//원소 기운: 매 턴 곁의 적에게 작은 피해 (재사용 대기 없음)
					int dmg = Math.max( 1, Math.round( level * s.a * skillBonus() ) );
					for (int n : PathFinder.NEIGHBOURS8){
						Char ch = Actor.findChar( m.pos + n );
						if (ch != null && ch.alignment == Char.Alignment.ENEMY && ch.isAlive()){
							hit( ch, dmg, m );
							if (ch.sprite != null) burst( ch.sprite, s.tint, 2 );
							com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( m, s, ch );
						}
					}
					return false;
				}
				case SPIT:
					if (Dungeon.level.distance( m.pos, enemy.pos ) >= 2 && shootAt( m, enemy, (int) s.a, s.b, s.buff, s )) return true;
					return false;
				default:
					break;
			}
			int dist = Dungeon.level.distance( m.pos, enemy.pos );
			switch (s.tpl){
				case PULSE_DEBUFF: {
					boolean any = false;
					for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
						if (e.alignment == Char.Alignment.ENEMY && e.isAlive() && Dungeon.level.distance( m.pos, e.pos ) <= (int) s.a
								&& m.fieldOfView != null && m.fieldOfView[e.pos]){
							debuff( e, s.buff, s.b, m );
							any = true;
						}
					}
					if (any){
						if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.SCREAM ), 3 );
						fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					}
					return any;
				}
				case TAUNT: {
					Buff.prolong( target, com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfAggression.Aggression.class, s.a );
					if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.SCREAM ), 2 );
					fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					return true;
				}
				case PULSE_DAMAGE: {
					boolean any = false;
					for (int n : PathFinder.NEIGHBOURS8){
						Char ch = Actor.findChar( m.pos + n );
						if (ch != null && ch.alignment == Char.Alignment.ENEMY){
							any = true;
							hit( ch, Math.round( (level / 2f + Random.NormalIntRange( 1, Math.max( 1, level ) )) * skillBonus() * s.b ), m );
							if (ch.isAlive() && s.buff != null) debuff( ch, s.buff, 1, m );
						}
					}
					if (any){
						CellEmitter.get( m.pos ).burst( Speck.factory( Speck.ROCK ), 8 );
						if (Dungeon.level.heroFOV[m.pos]) PixelScene.shake( 1, 0.3f );
						Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f );
						fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					}
					return any;
				}
				case DASH: {
					if (dist < 2 || dist > (int) s.a || m.rooted) return false;
					Ballistica path = new Ballistica( m.pos, enemy.pos, Ballistica.PROJECTILE );
					if (path.collisionPos != enemy.pos || path.dist < 2) return false;
					int dest = path.path.get( path.dist - 1 );
					if (Actor.findChar( dest ) != null || !Dungeon.level.passable[dest] || Dungeon.level.avoid[dest]) return false;
					int from = m.pos;
					m.pos = dest;
					Dungeon.level.occupyCell( m );
					if (m.sprite != null) m.sprite.move( from, dest );
					hit( enemy, Math.round( m.damageRoll() * dmgMul() * s.b ), m );
					if (enemy.sprite != null) enemy.sprite.flash();
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f );
					fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					return true;
				}
				case BLINK: {
					if (dist < 2 || dist > (int) s.a) return false;
					ArrayList<Integer> spots = new ArrayList<>();
					for (int n : PathFinder.NEIGHBOURS8){
						int c = enemy.pos + n;
						if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) spots.add( c );
					}
					if (spots.isEmpty()) return false;
					com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation.appear( m, Random.element( spots ) );
					fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					return true;
				}
				case PULL: {
					if (dist < 2 || dist > (int) s.a || Char.hasProp( enemy, Char.Property.IMMOVABLE )) return false;
					Ballistica path = new Ballistica( m.pos, enemy.pos, Ballistica.PROJECTILE );
					if (path.collisionPos != enemy.pos) return false;
					int dest = path.path.get( 1 );
					if (Actor.findChar( dest ) != null || !Dungeon.level.passable[dest]) return false;
					int from = enemy.pos;
					enemy.pos = dest;
					Dungeon.level.occupyCell( enemy );
					if (enemy.sprite != null) enemy.sprite.move( from, dest );
					Buff.prolong( enemy, Cripple.class, 2f );
					Sample.INSTANCE.play( Assets.Sounds.CHAINS, 0.8f );
					fx( m, "fx_skill", CharSprite.WARNING, s.title() );
					return true;
				}
				default:
					return false;
			}
		}

		private boolean shoot( Mob m, Char enemy ){
			return shootAt( m, enemy, 6, 1.3f, null, Skill.CORRODE );
		}

		//멀리 있는 적에게 쏘는 기술 (파편 포격·돌 던지기)
		boolean shootAt( Mob m, Char enemy, int range, float mult, Class<? extends Buff> debuffCls, Skill s ){
			if (Dungeon.level.distance( m.pos, enemy.pos ) > range || m.fieldOfView == null || !m.fieldOfView[enemy.pos]) return false;
			Ballistica path = new Ballistica( m.pos, enemy.pos, Ballistica.PROJECTILE );
			if (path.collisionPos != enemy.pos) return false;
			int dmg = Math.round( (level / 2f + Random.NormalIntRange( 1, Math.max( 1, level ) )) * skillBonus() * mult );
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature sg = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m );
			if (sg != null){
				sg.shoot( m.sprite, enemy.pos, null, true );
			} else if (m.sprite != null && m.sprite.parent != null){
				com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.boltFromChar( m.sprite.parent,
						s == Skill.SAP_ROCK ? com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.EARTH
								: s == Skill.EV_SPIT ? com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.POISON
								: com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.FORCE, m.sprite, enemy.pos, null );
			}
			hit( enemy, dmg, m );
			if (enemy.isAlive() && debuffCls != null) debuff( enemy, debuffCls, 2f, m );
			if (enemy.sprite != null) enemy.sprite.flash();
			Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 0.7f, 1.3f );
			flair( m, s, true );
			return true;
		}

		//불러내기: 곁의 빈칸에 잠깐 함께 싸우는 몬스터 (경험치·전리품 없음, 시간이 다 되면 사라짐)
		boolean summon( Mob m, Skill s ){
			ArrayList<Integer> cells = new ArrayList<>();
			for (int n : PathFinder.NEIGHBOURS8){
				int c = m.pos + n;
				if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) cells.add( c );
			}
			if (cells.isEmpty()) return false;
			Random.shuffle( cells );
			int n = Math.min( cells.size(), (int) s.a );
			for (int i = 0; i < n; i++){
				Mob minion = Reflection.newInstance( minionOf( s ) );
				if (minion == null) continue;
				minion.alignment = Char.Alignment.ALLY;
				minion.EXP = 0;
				minion.maxLvl = -1;
				minion.lootChance = 0;
				minion.HT = minion.HP = Math.max( 3, Math.round( target.HT * 0.25f ) );
				minion.state = minion.HUNTING;
				minion.pos = cells.get( i );
				GameScene.add( minion );
				Buff.affect( minion, Minion.class ).set( (int) s.b );
				if (m.enemy != null) minion.aggro( m.enemy );
				if (minion.sprite != null) burst( minion.sprite, s.tint, 5 );
			}
			flair( m, s, true );
			return true;
		}

		//flair()를 부르는 기술 (전용 이펙트를 거기서 띄움)
		private static boolean flairs( Skill s ){
			return s.tpl == Tpl.SHIELD_TAMER || s.tpl == Tpl.SPIT || s.tpl == Tpl.SHED || s.tpl == Tpl.SUMMON || s.exclusive;
		}

		//고유 기술이 터질 때: 기술 빛깔의 파편과 (자주 터지지 않는 기술은) 이름
		void flair( Mob m, Skill s, boolean name ){
			if (m.sprite == null || m.sprite.parent == null) return;
			if (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ) == null) burst( m.sprite, s.tint, 5 );   //전용 이펙트가 있으면 파편은 뺌
			if (name) m.sprite.showStatus( s.tint, s.title() );
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( m, s, m.enemy );
		}

		//지휘관: 지금 노릴 적 (공격 지시 대상 → 싸우던 적 → 가장 가까운 적)
		public Char commandTarget( Mob m ){
			if (focusId >= 0){
				Actor fa = Actor.findById( focusId );
				if (fa instanceof Char && ((Char) fa).isAlive()) return (Char) fa;
			}
			if (m.enemy != null && m.enemy.isAlive() && m.enemy.alignment == Char.Alignment.ENEMY
					&& Actor.findChar( m.enemy.pos ) == m.enemy && Dungeon.level.heroFOV[m.enemy.pos]) return m.enemy;
			Char best = null;
			for (Mob e : Dungeon.level.mobs){
				if (e.alignment != Char.Alignment.ENEMY || !e.isAlive() || !Dungeon.level.heroFOV[e.pos]) continue;
				int d = Dungeon.level.distance( m.pos, e.pos );
				if (d > 6) continue;
				if (best == null || d < Dungeon.level.distance( m.pos, best.pos )) best = e;
			}
			return best;
		}

		//필살 공격: 동료가 그 자리에서 강력한 일격 (붙어 있으면 내려치고 밀쳐 냄, 떨어져 있으면 힘을 모아 쏨)
		public boolean signature( Mob m ){
			Char t = commandTarget( m );
			if (t == null) return false;
			boolean adj = Dungeon.level.adjacent( m.pos, t.pos );
			if (!adj){
				Ballistica path = new Ballistica( m.pos, t.pos, Ballistica.PROJECTILE );
				if (path.collisionPos != t.pos) return false;
			}
			float mult = 2.5f * (1f + 0.2f * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.SIGNATURE_DRILL ));
			int dmg = Math.round( m.damageRoll() * dmgMul() * mult );
			dmg = onPartnerHit( this, m, t, dmg, adj );
			if (!adj && m.sprite != null && m.sprite.parent != null){
				com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.boltFromChar( m.sprite.parent,
						com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.FORCE, m.sprite, t.pos, null );
			}
			hit( t, dmg, m );
			if (t.sprite != null){
				t.sprite.flash();
				burst( t.sprite, 0xFFE070, 10 );
			}
			if (adj && t.isAlive() && !Char.hasProp( t, Char.Property.IMMOVABLE )){
				Ballistica knock = new Ballistica( t.pos, Ballistica.beyond( m.pos, t.pos ), Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( t, knock, 2, false, true, m );
			}
			if (Dungeon.level.heroFOV[m.pos]) PixelScene.shake( 2, 0.3f );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.9f );
			fx( m, "fx_signature", CharSprite.WARNING );
			return true;
		}

		// ── 고유 액티브 기술 (테이머가 동료 창에서 씀)
		public int activeCd = 0;

		public boolean activeReady(){ return activeCd <= 0; }

		//썼으면 true (노릴 적이 없거나 닿지 않으면 false, 재사용 대기도 걸리지 않음)
		public boolean useActive( Mob m ){
			if (!activeReady() || m == null || !m.isAlive()) return false;
			Active a = activeOf( m );
			boolean ok;
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature sg = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m );
			Char seen = commandTarget( m );
			int seenPos = seen == null ? m.pos : seen.pos;
			switch (a.kind){
				case GUARD: ok = actGuard( m, a ); break;
				case HEAL: ok = actHeal( m, a ); break;
				case RAGE: ok = actRage( m, a ); break;
				case STEALTH: ok = actStealth( m, a ); break;
				case SWARM: ok = summon( m, Skill.RAT_SWARM ); if (ok) summon( m, Skill.RAT_SWARM ); break;
				case NOVA: ok = actNova( m, a ); break;
				default: {
					Char t = seen;
					ok = t != null && actTarget( m, a, t );
				}
			}
			if (ok){
				activeCd = a.cd;
				if (sg != null){
					com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.cast( m, seen );
					sg.onActive( m, a, seen, seenPos );
				}
				if (m.sprite != null && m.sprite.parent != null){
					m.sprite.showStatus( a.color, a.title() );
					burst( m.sprite, a.color, 8 );
				}
				GLog.p( Messages.get( TamerPartner.class, "act_used", m.name(), a.title() ) );
			}
			return ok;
		}

		private int actDamage( Mob m, Active a, Char t ){
			int dmg = Math.round( m.damageRoll() * dmgMul() * a.mult );
			//악마의 눈은 고유 기술로 쏘는 광선도 상한을 따름
			if (m instanceof Eye) dmg = Math.min( dmg, eyeBeamCap( this, t ) );
			return Math.max( 1, dmg );
		}

		private void actHit( Mob m, Active a, Char t ){
			if (t == null || !t.isAlive() || t.alignment != Char.Alignment.ENEMY) return;
			if (a.mult > 0){
				hit( t, actDamage( m, a, t ), m );
				if (t.sprite != null){
					t.sprite.flash();
					burst( t.sprite, a.color, 6 );
				}
			}
			if (t.isAlive() && a.buff != null) debuff( t, a.buff, a.dur, m );
		}

		private boolean actTarget( Mob m, Active a, Char t ){
			int dist = Dungeon.level.distance( m.pos, t.pos );
			switch (a.kind){
				case STRIKE: {
					boolean adj = Dungeon.level.adjacent( m.pos, t.pos );
					if (!adj){
						if (kind() == Kind.MELEE && !(m instanceof Scorpio)) return false;   //근접형은 붙어 있어야 함
						Ballistica path = new Ballistica( m.pos, t.pos, Ballistica.PROJECTILE );
						if (path.collisionPos != t.pos || dist > 8) return false;
						if (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ) != null){
							com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ).shoot( m.sprite, t.pos, null, true );
						} else if (m.sprite != null && m.sprite.parent != null){
							com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.boltFromChar( m.sprite.parent,
									com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.FORCE, m.sprite, t.pos, null );
						}
					} else if (m.sprite != null && com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ) == null){
						m.sprite.attack( t.pos );
					}
					actHit( m, a, t );
					//신부의 입맞춤: 준 피해로 테이머와 자신을 회복
					if (a == Active.BRIDE){
						heal( m, Math.round( m.HT * 0.15f ) );
						heal( Dungeon.hero, Math.round( Dungeon.hero.HT * 0.1f ) );
					}
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.9f );
					return true;
				}
				case BLAST: {
					Ballistica path = new Ballistica( m.pos, t.pos, Ballistica.PROJECTILE );
					if (path.collisionPos != t.pos || dist > 7) return false;
					if (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ) != null){
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ).shoot( m.sprite, t.pos, null, true );
					} else if (m.sprite != null && m.sprite.parent != null){
						com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.boltFromChar( m.sprite.parent,
								com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.EARTH, m.sprite, t.pos, null );
					}
					actHit( m, a, t );
					for (int n : PathFinder.NEIGHBOURS8){
						Char ch = Actor.findChar( t.pos + n );
						if (ch != null && ch != t) actHit( m, a, ch );
					}
					CellEmitter.get( t.pos ).burst( Speck.factory( Speck.ROCK ), 8 );
					if (Dungeon.level.heroFOV[t.pos]) PixelScene.shake( 1, 0.3f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f );
					return true;
				}
				case LINE: {
					if (dist > a.range) return false;
					Ballistica beam = new Ballistica( m.pos, t.pos, Ballistica.STOP_SOLID );
					boolean hits = false;
					for (int c : beam.subPath( 1, beam.dist )) if (c == t.pos) hits = true;
					if (!hits) return false;
					if (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ) != null){
						//지나가는 칸마다 전용 이펙트가 차례로 터짐
						int step = 0;
						for (int c : beam.subPath( 1, beam.dist )){
							com.shatteredpixel.shatteredpixeldungeon.effects.SummonFx.show( com.shatteredpixel.shatteredpixeldungeon.effects.SummonFx.HIT,
									com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ).ordinal(), c, 1.1f, false, 0.035f * step++ );
						}
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m ).shoot( m.sprite, beam.collisionPos, null, true );
					} else if (m.sprite != null && m.sprite.parent != null){
						m.sprite.parent.add( m instanceof Eye
								? new com.shatteredpixel.shatteredpixeldungeon.effects.Beam.DeathRay( m.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( beam.collisionPos ) )
								: new com.shatteredpixel.shatteredpixeldungeon.effects.Beam.LightRay( m.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( beam.collisionPos ) ) );
					}
					for (int c : beam.subPath( 1, beam.dist )){
						Char ch = Actor.findChar( c );
						if (ch != null) actHit( m, a, ch );
					}
					Sample.INSTANCE.play( m instanceof Eye ? Assets.Sounds.RAY : Assets.Sounds.LIGHTNING, 0.8f );
					return true;
				}
				case LEAP: {
					if (dist > a.range || m.rooted) return false;
					if (dist >= 2){
						Ballistica path = new Ballistica( m.pos, t.pos, Ballistica.PROJECTILE );
						if (path.collisionPos != t.pos) return false;
						int dest = path.path.get( path.dist - 1 );
						if (Actor.findChar( dest ) != null || !Dungeon.level.passable[dest] || Dungeon.level.avoid[dest]) return false;
						int from = m.pos;
						m.pos = dest;
						Dungeon.level.occupyCell( m );
						if (m.sprite != null) m.sprite.move( from, dest );
					}
					actHit( m, a, t );
					if (a == Active.KNIGHT && t.isAlive() && !Char.hasProp( t, Char.Property.IMMOVABLE )){
						Ballistica knock = new Ballistica( t.pos, Ballistica.beyond( m.pos, t.pos ), Ballistica.MAGIC_BOLT );
						WandOfBlastWave.throwChar( t, knock, 2, false, true, m );
					}
					if (a == Active.BAT) heal( m, Math.round( m.HT * 0.2f ) );
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.9f );
					return true;
				}
				case PULL: {
					if (dist > a.range) return false;
					if (dist >= 2){
						if (Char.hasProp( t, Char.Property.IMMOVABLE )) return false;
						Ballistica path = new Ballistica( m.pos, t.pos, Ballistica.PROJECTILE );
						if (path.collisionPos != t.pos) return false;
						int dest = path.path.get( 1 );
						if (Actor.findChar( dest ) != null || !Dungeon.level.passable[dest]) return false;
						int from = t.pos;
						t.pos = dest;
						Dungeon.level.occupyCell( t );
						if (t.sprite != null) t.sprite.move( from, dest );
						Sample.INSTANCE.play( Assets.Sounds.CHAINS, 0.8f );
					}
					actHit( m, a, t );
					return true;
				}
				default:
					return false;
			}
		}

		private boolean actNova( Mob m, Active a ){
			boolean any = false;
			for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (e.alignment == Char.Alignment.ENEMY && e.isAlive() && Dungeon.level.distance( m.pos, e.pos ) <= a.range
						&& m.fieldOfView != null && m.fieldOfView[e.pos]){
					actHit( m, a, e );
					any = true;
				}
			}
			if (any){
				CellEmitter.center( m.pos ).burst( Speck.factory( Speck.ROCK ), 8 );
				if (Dungeon.level.heroFOV[m.pos]) PixelScene.shake( 1, 0.3f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f );
			}
			return any;
		}

		private boolean actGuard( Mob m, Active a ){
			Buff.affect( m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( Math.max( 1, Math.round( m.HT * a.mult ) ) );
			if (Dungeon.hero.isAlive()){
				Buff.affect( Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class ).setShield( Math.max( 1, Math.round( Dungeon.hero.HT * a.mult / 2f ) ) );
				if (Dungeon.hero.sprite != null) burst( Dungeon.hero.sprite, a.color, 6 );
			}
			Buff.prolong( m, com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfAggression.Aggression.class, a.range );
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.9f );
			return true;
		}

		private boolean actHeal( Mob m, Active a ){
			if (Dungeon.hero.isAlive()) heal( Dungeon.hero, Math.max( 1, Math.round( Dungeon.hero.HT * a.mult ) ) );
			for (Mob p : activePartners()) heal( p, Math.max( 1, Math.round( p.HT * a.mult * 1.25f ) ) );
			Sample.INSTANCE.play( Assets.Sounds.DRINK, 0.8f, 1.3f );
			return true;
		}

		private boolean actRage( Mob m, Active a ){
			Buff.prolong( m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline.class, a.range );
			if (a.dur > 0){
				//함께 싸우는 모두에게
				for (Mob p : activePartners()) if (p != m) Buff.prolong( p, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline.class, a.range );
				if (Dungeon.hero.isAlive()) Buff.prolong( Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline.class, a.range );
			}
			if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.SCREAM ), 3 );
			Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.8f );
			return true;
		}

		private boolean actStealth( Mob m, Active a ){
			Buff.affect( m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility.class, a.range );
			counter = true;   //다음 공격이 강해짐 (역습과 같은 배율)
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.WOOL ), 6 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
			return true;
		}

		//지시받은 기술은 재사용 대기를 무시하고 바로 씀
		public boolean forceSkill( Mob m, Skill s ){
			Char t = commandTarget( m );
			boolean ok;
			if (s.tpl == Tpl.HEAL_SELF || s.tpl == Tpl.SHED){
				heal( target, Math.round( target.HT * s.b ) );
				flair( m, s, true );
				ok = true;
			} else if (t == null){
				ok = (s.tpl == Tpl.BARRIER || s.tpl == Tpl.HEAL_ALLY) && activate( m, s, null, true );
			} else {
				ok = activate( m, s, t, true );
			}
			if (ok){
				use( s );
				if (!flairs( s )) com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( m, s, t );
			}
			return ok;
		}

		//지시로 쓸 수 있는 기술 (재사용 대기가 있는 기술)
		public ArrayList<Skill> orderable(){
			ArrayList<Skill> out = new ArrayList<>();
			for (Skill s : skills) if (s.cd > 0 && s.tpl != Tpl.KNOCK && s.tpl != Tpl.BARRAGE) out.add( s );
			return out;
		}

		private void fx( Mob m, String key, int color, Object... args ){
			if (m.sprite != null && m.sprite.parent != null) m.sprite.showStatus( color, Messages.get( TamerPartner.class, key, args ) );
		}

		@Override
		public String name(){
			return Messages.get( TamerPartner.class, "bond_name" );
		}

		@Override
		public String desc(){
			return Messages.get( TamerPartner.class, "bond_desc", level );
		}

		@Override
		public int icon(){
			return BuffIndicator.HEART;
		}

		@Override
		public void tintIcon( Image icon ){
			icon.hardlight( 0x7FE0FF );
		}

		//동료 몬스터 머리 위에 작은 캡슐 표시 (적과 헷갈리지 않게)
		private transient Mark mark;

		@Override
		public void fx( boolean on ){
			if (on && target != null && target.sprite != null && target.sprite.parent != null){
				if (mark != null) mark.killAndErase();
				mark = new Mark( target.sprite );
				target.sprite.parent.add( mark );
			} else if (!on && mark != null){
				mark.killAndErase();
				mark = null;
			}
		}

		private static final String UID = "uid", LEVEL = "level", EXP = "exp", TP = "tp", NATIVE = "native", BASE_HT = "base_ht",
				SKILLS = "skills", EXCL = "exclusive", CD_KEYS = "cd_keys", CD_VALS = "cd_vals", REGEN = "regen", COUNTER = "counter",
				DEVOURED = "devoured", LAST_STAND = "last_stand", ORDER = "order", ORDER_POS = "order_pos", FOCUS = "focus",
				ACTIVE_CD = "active_cd";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( UID, uid );
			bundle.put( LEVEL, level );
			bundle.put( EXP, exp );
			bundle.put( TP, tp );
			bundle.put( NATIVE, nativeLvl );
			bundle.put( BASE_HT, baseHT );
			String[] s = new String[skills.size()];
			for (int i = 0; i < s.length; i++) s[i] = skills.get( i ).name();
			bundle.put( SKILLS, s );
			if (exclusive != null) bundle.put( EXCL, exclusive.name() );
			String[] ck = new String[cds.size()]; int[] cv = new int[cds.size()];
			int i = 0;
			for (Skill k : cds.keySet()){ ck[i] = k.name(); cv[i] = cds.get( k ); i++; }
			bundle.put( CD_KEYS, ck ); bundle.put( CD_VALS, cv );
			bundle.put( REGEN, regen );
			bundle.put( COUNTER, counter );
			bundle.put( DEVOURED, devoured );
			bundle.put( LAST_STAND, lastStandDepth );
			bundle.put( ORDER, order );
			bundle.put( ORDER_POS, orderPos );
			bundle.put( "post_moving", postMoving );
			bundle.put( FOCUS, focusId );
			bundle.put( ACTIVE_CD, activeCd );
			bundle.put( "stars", stars );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			uid = bundle.getInt( UID );
			level = bundle.getInt( LEVEL );
			exp = bundle.getInt( EXP );
			tp = bundle.getInt( TP );
			nativeLvl = bundle.getInt( NATIVE );
			baseHT = bundle.getInt( BASE_HT );
			skills.clear();
			if (bundle.contains( SKILLS )){
				for (String n : bundle.getStringArray( SKILLS )){
					try { skills.add( Skill.valueOf( n ) ); } catch (Exception ignored){}
				}
			}
			exclusive = null;
			if (bundle.contains( EXCL )){
				try { exclusive = Skill.valueOf( bundle.getString( EXCL ) ); } catch (Exception ignored){}
			}
			cds.clear();
			if (bundle.contains( CD_KEYS )){
				String[] ck = bundle.getStringArray( CD_KEYS ); int[] cv = bundle.getIntArray( CD_VALS );
				for (int i = 0; i < ck.length; i++){
					try { cds.put( Skill.valueOf( ck[i] ), cv[i] ); } catch (Exception ignored){}
				}
			}
			regen = bundle.getInt( REGEN );
			counter = bundle.getBoolean( COUNTER );
			devoured = bundle.getInt( DEVOURED );
			lastStandDepth = bundle.contains( LAST_STAND ) ? bundle.getInt( LAST_STAND ) : -1;
			stars = bundle.contains( "stars" ) ? bundle.getInt( "stars" ) : 0;
			order = bundle.getInt( ORDER );
			orderPos = bundle.contains( ORDER_POS ) ? bundle.getInt( ORDER_POS ) : -1;
			postMoving = bundle.getBoolean( "post_moving" );
			focusId = bundle.contains( FOCUS ) ? bundle.getInt( FOCUS ) : -1;
			activeCd = bundle.getInt( ACTIVE_CD );
		}
	}

	//적에게 나쁜 효과 걸기 (출혈·독은 동료 레벨에 따라 세짐)
	public static void debuff( Char e, Class<? extends Buff> cls, float dur, Mob src ){
		if (cls == null || e == null || !e.isAlive()) return;
		Bond b = bond( src );
		int lvl = b == null ? 1 : b.level;
		if (cls == Bleeding.class) Buff.affect( e, Bleeding.class ).set( 2 + lvl / 3f );
		else if (cls == Poison.class) Buff.affect( e, Poison.class ).set( 4 + lvl / 3f );
		else if (cls == Ooze.class) Buff.affect( e, Ooze.class ).set( Ooze.DURATION );
		else if (cls == Burning.class) Buff.affect( e, Burning.class ).reignite( e, 3f );
		else if (cls == Charm.class){ Charm c = Buff.affect( e, Charm.class, dur ); c.object = src == null ? 0 : src.id(); }
		else if (cls == Terror.class){ Terror t = Buff.affect( e, Terror.class, dur ); t.object = src == null ? 0 : src.id(); }
		else if (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff.class.isAssignableFrom( cls )){
			Buff.prolong( e, (Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff>) cls, dur );
		} else {
			Buff.affect( e, cls );
		}
	}

	//정보 창 맨 위에 붙는 동료 한 줄: 레벨·체력·경험치·기술
	public static String infoLine( Mob m ){
		Bond b = m.buff( Bond.class );
		if (b == null) return "";
		String s = Messages.get( TamerPartner.class, "info_head", b.level,
				b.level >= MAX_LEVEL ? "-" : (b.exp + "/" + expToLevel( b.level )),
				Messages.get( TamerPartner.class, "kind_" + kindOf( m ).name().toLowerCase( java.util.Locale.ENGLISH ) ) );
		ArrayList<String> names = new ArrayList<>();
		for (Skill k : b.stars()) names.add( "★" + k.title() );
		for (Skill k : b.skills) names.add( k.title() );
		if (!names.isEmpty()) s += "\n" + Messages.get( TamerPartner.class, "info_skills", String.join( ", ", names ) );
		//석상의 장비 보너스
		if (b.gearWeapon() != null || b.gearArmor() != null){
			s += "\n" + Messages.get( TamerPartner.class, "info_gear", b.gearDmgPct(), b.gearAcc(), b.gearDR(), b.gearEva() );
		}
		return s;
	}

	public static Bond bond( Char c ){
		return c instanceof Mob ? c.buff( Bond.class ) : null;
	}

	//잠시 나타났다 사라지는 소환수 (소환사 갑옷 능력 '전설 현현'): 소환서에 들지 않고, 나와 있는 수에도 세지 않음
	private static boolean passing( Mob m ){
		return m.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.LegendCall.Manifest.class ) != null;
	}

	//화면(그리는 스레드)에서도 물어보므로 베껴 둔 목록으로 봄. 그사이에 몹이 늘거나 줄면 다시 베낌 (예전에는 드물게 게임이 꺼졌음)
	private static Mob[] mobsNow(){
		for (int i = 0; i < 4; i++){
			try {
				return Dungeon.level.mobs.toArray( new Mob[0] );
			} catch (RuntimeException e){
				//바뀌는 사이에 베끼다 어긋남
			}
		}
		return new Mob[0];
	}

	//나와 있는 동료 모두 (무리 지휘관은 여럿을 함께 꺼냄)
	public static ArrayList<Mob> activePartners(){
		ArrayList<Mob> out = new ArrayList<>();
		if (Dungeon.level == null) return out;
		for (Mob m : mobsNow()){
			if (m != null && m.buff( Bond.class ) != null && m.isAlive() && !passing( m )) out.add( m );
		}
		return out;
	}

	//한 번에 꺼내 둘 수 있는 동료 수: 기본 2, 캡슐 +5 이상이면 1 더
	//무리 지휘관은 1 더 (+큰 무리 특성 한 점마다 1)
	public static final int OUT_UPGRADE = 5;
	public static int maxOut(){
		Hero h = Dungeon.hero;
		boolean vault = TamingCapsule.get() instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault;
		int n = 2 + (!vault && TamingCapsule.capLevel() >= OUT_UPGRADE ? 1 : 0);
		if (h != null && h.subClass == com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.PACKMASTER){
			n += 1 + h.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.LARGER_PACK );
		}
		return n;
	}

	public static Mob activePartner(){
		if (Dungeon.level == null) return null;
		for (Mob m : mobsNow()){
			if (m != null && m.buff( Bond.class ) != null && m.isAlive() && !passing( m )) return m;
		}
		return null;
	}

	//새 동료 만들기 (잡을 때)
	// ───────────────────────── 석상의 장비 ─────────────────────────

	//움직이는 석상·갑옷 입은 석상이 들고 있던 무기·갑옷을 담아 둠 (쓰러뜨려 떨어뜨린 것과 별개로 동료가 그대로 지님)
	//석상 동료의 장비 마법부여·각인 발동 보너스: 레벨마다 +2%p (30레벨 +60%)
	public static float gearProcBonus( Char ch ){
		if (!(ch instanceof Statue)) return 0;
		Bond b = bond( ch );
		return b == null ? 0 : 0.02f * b.level;
	}

	public static Bundle gearOf( Mob m ){
		if (!(m instanceof Statue) || ((Statue) m).weapon == null) return null;
		Bundle g = new Bundle();
		g.put( "weapon", ((Statue) m).weapon );
		if (m instanceof ArmoredStatue && ((ArmoredStatue) m).armor != null) g.put( "armor", ((ArmoredStatue) m).armor );
		return g;
	}

	static void applyGear( Statue s, Bundle g ){
		s.createWeapon( false );
		if (g == null) return;
		try {
			if (g.contains( "weapon" )){
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon w = (com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon) g.get( "weapon" );
				if (w != null){
					w.cursed = false;
					w.identify( false );
					s.weapon = w;
				}
			}
			if (s instanceof ArmoredStatue && g.contains( "armor" )){
				com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor a = (com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor) g.get( "armor" );
				if (a != null){
					a.cursed = false;
					a.identify( false );
					((ArmoredStatue) s).armor = a;
				}
			}
		} catch (Exception ignored){}
	}

	public static Mob create( Class<? extends Mob> cls, int level, int uid, Class<? extends ChampionEnemy> champion ){
		return create( cls, level, uid, champion, false );
	}

	public static Mob create( Class<? extends Mob> cls, int level, int uid, Class<? extends ChampionEnemy> champion, boolean golden ){
		return create( cls, level, uid, champion, golden, null );
	}

	public static Mob create( Class<? extends Mob> cls, int level, int uid, Class<? extends ChampionEnemy> champion, boolean golden, Bundle gear ){
		if (golden) level = Math.min( MAX_LEVEL, level + 2 );
		//잡은 동료도 테이머 레벨 +2를 넘지 않음
		level = Math.min( level, levelCap() );
		Mob m = Reflection.newInstance( cls );
		if (m == null) return null;
		//깊이에 맞춰 능력치가 정해지는 몬스터는 동료 레벨에 맞춰 새로 만듦
		if (m instanceof Statue) applyGear( (Statue) m, gear );
		if (m instanceof Mimic) ((Mimic) m).setLevel( level );
		if (m instanceof Wraith) ((Wraith) m).adjustStats( level );
		Bond b = new Bond();
		b.uid = uid;
		b.level = level;
		b.nativeLvl = (m instanceof Mimic || m instanceof Wraith) ? level : nativeLevel( m );
		//망령은 원래 한 대에 흩어지지만 동료로는 버틸 만한 체력을 가짐 (대신 회피가 줄어듦)
		b.baseHT = m instanceof Wraith ? Math.max( 4, Math.round( hpCurve( level ) * 0.5f ) ) : Math.max( 1, m.HT );
		b.tp = 1 + level / 4 + Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.DRILL_MASTER );
		b.exclusive = EXCLUSIVE.get( cls );
		if (champion != null){
			b.exclusive = Skill.CHAMPION;
			Buff.affect( m, champion );
		}
		//금빛 기운: 가르칠 수 있는 기술 하나를 이미 알고 있음
		if (golden){
			ArrayList<Skill> can = new ArrayList<>();
			for (Skill s : learnable( m )) if (learnLevel( m, s ) <= b.level) can.add( s );
			if (!can.isEmpty()) b.skills.add( Random.element( can ) );
		}
		b.attachTo( m );
		m.HT = b.computeHT();
		m.HP = m.HT;
		m.state = m.WANDERING;
		return m;
	}

	// ───────────────────────── Char·Mob 에서 부르는 갈고리 ─────────────────────────

	public static float accuracy( Char attacker, float acu ){
		Bond b = bond( attacker );
		return b == null ? acu : Math.max( 1, acu + b.accBonus() );
	}

	public static float evasion( Char defender, float def ){
		Bond b = bond( defender );
		if (b == null) return def;
		//망령 동료는 체력이 있는 대신 원래의 엄청난 회피가 줄어듦
		if (defender instanceof Wraith) def *= 0.4f;
		return Math.max( 0, def + b.evaBonus() );
	}

	//공격을 피했을 때 (Char.attack 에서)
	public static void onDodge( Char attacker, Char defender ){
		Bond d = bond( defender );
		if (d != null && d.has( Skill.FLURRY ) && !d.counter && attacker != null && attacker.alignment == Char.Alignment.ENEMY){
			d.counter = true;
			if (defender.sprite != null && defender.sprite.parent != null){
				defender.sprite.showStatus( CharSprite.POSITIVE, Messages.get( TamerPartner.class, "fx_counter" ) );
			}
		}
	}

	public static int bonusDR( Char defender ){
		Bond b = bond( defender );
		if (b == null) return 0;
		int max = b.drBonus();
		return max <= 0 ? 0 : Random.NormalIntRange( 0, max );
	}

	public static float meleeFactor( Char attacker, Char enemy ){
		Bond b = bond( attacker );
		if (b != null){
			float f = b.dmgMul();
			boolean adj = enemy != null && Dungeon.level.adjacent( attacker.pos, enemy.pos );
			if (b.counter){
				f *= 1.4f;
				b.counter = false;
			}
			if (adj){
				for (Skill s : b.skills) if (s.tpl == Tpl.KNOCK && b.ready( s )) f *= 1f + s.a;
			} else if (enemy != null){
				f *= rangedFactor( b, (Mob) attacker, enemy );   //전갈처럼 떨어져서 치는 공격
			}
			f *= packHunt( (Mob) attacker, enemy );
			//공격 지시 대상에게는 피해 +20%
			if (enemy != null && b.focusId == enemy.id()) f *= 1.2f;
			if (enemy != null && enemy.buff( PackMark.class ) != null){
				f *= 1f + (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero ) ? 0.06f : 0.15f) * Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_TACTICS );
			}
			return f;
		}
		//놀 백부장 동료가 곁에 있으면 테이머도 힘이 남
		if (attacker == Dungeon.hero && enemy != null && enemy.buff( Hunted.class ) != null){
			return (1f + enemy.buff( Hunted.class ).bonus) * commandBonus( attacker );
		}
		return commandBonus( attacker );
	}

	static float commandBonus( Char attacker ){
		if (attacker == Dungeon.hero){
			for (Mob p : activePartners()){
				Bond pb = bond( p );
				if (pb != null && pb.has( Skill.COMMAND ) && Dungeon.level.distance( p.pos, attacker.pos ) <= 3) return 1.1f;
			}
		}
		return 1f;
	}

	//무리 사냥 (무리 지휘관): 다른 동료가 그 적의 2칸 안에 있으면 피해 +10%씩
	static float packHunt( Mob partner, Char enemy ){
		float prey = com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.HuntCall.bonus( enemy );   //사냥감 (목덜미 물기)
		int pts = Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_HUNT );
		if (pts <= 0 || enemy == null) return prey;
		for (Mob o : activePartners()){
			if (o != partner && Dungeon.level.distance( o.pos, enemy.pos ) <= 2) return prey * (1f + 0.1f * pts);
		}
		return prey;
	}

	//떨어진 적을 칠 때의 배율 (명사수·집중 사격 등). 집중 사격은 여기서 소모됨
	static float rangedFactor( Bond b, Mob p, Char target ){
		float f = 1f;
		int dist = Dungeon.level.distance( p.pos, target.pos );
		if (dist < 2) return f;
		for (Skill s : b.skills){
			if (s.tpl == Tpl.RANGED_BONUS && dist >= (int) s.b) f *= 1f + s.a;
			if (s.tpl == Tpl.BARRAGE && b.ready( s )){
				f *= s.a;
				b.use( s );
				if (p.sprite != null && p.sprite.parent != null) p.sprite.showStatus( CharSprite.WARNING, s.title() );
				com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( p, s, target );
			}
		}
		//원거리 강화 기술이 겹쳐도 1.6배까지
		return Math.min( f, 1.6f );
	}

	//기술로 한 번의 공격에 더해지는 피해는 원래 피해의 +50%까지 (여러 기술이 겹쳐도)
	public static final float HIT_BONUS_CAP = 0.5f;

	//동료가 적을 맞혔을 때 걸리는 효과 (근접은 그대로, 원거리형은 원거리 공격에도). 늘어난 피해를 돌려줌
	static int onPartnerHit( Bond b, Mob partner, Char enemy, int dmg, boolean melee ){
		int out = onPartnerHitRaw( b, partner, enemy, dmg, melee );
		return EvolvedTraits.finish( b, partner, enemy, Math.min( out, Math.round( dmg * (1f + HIT_BONUS_CAP) ) ), melee );
	}

	private static int onPartnerHitRaw( Bond b, Mob partner, Char enemy, int dmg, boolean melee ){
		for (Skill s : b.skills){
			switch (s.tpl){
				case ON_HIT:
					if (Random.Float() < s.a){
						debuff( enemy, s.buff, s.b, partner );
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					}
					break;
				case HIT_EXTRA:
					if (Random.Float() < s.a){
						dmg += Math.round( dmg * s.b );
						if (enemy.sprite != null) enemy.sprite.flash();
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					}
					break;
				case LOW_HP_DMG:
					//피해는 dmgMul에서 이미 늘어남
					if (partner.HP < partner.HT * 0.5f) com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					break;
				case HIT_HEAL:
					heal( partner, Math.round( dmg * s.a ) );
					com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					break;
				case BONUS_VS:
					if (s.buff != null && enemy.buff( s.buff ) != null){
						dmg += Math.round( dmg * s.a );
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					}
					break;
				case KNOCK:
					if (melee && b.ready( s )){
						b.use( s );
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
						if (enemy.isAlive() && !Char.hasProp( enemy, Char.Property.IMMOVABLE )){
							Ballistica knock = new Ballistica( enemy.pos, Ballistica.beyond( partner.pos, enemy.pos ), Ballistica.MAGIC_BOLT );
							WandOfBlastWave.throwChar( enemy, knock, 1, false, true, partner );
						}
					}
					break;
				case EXECUTE:
					//마무리: 체력이 적게 남은 적에게 더 세게
					if (enemy.HP <= enemy.HT * s.a){
						dmg += Math.round( dmg * s.b );
						b.flair( partner, s, false );
					}
					break;
				case AMBUSH:
					//매복: 이 동료를 노리지 않던 적에게 더 세게
					if (enemy instanceof Mob && ((Mob) enemy).enemy != partner){
						dmg += Math.round( dmg * s.a );
						b.flair( partner, s, false );
					}
					break;
				case DOUBLE:
					//연속 공격: 한 번 더 몰아침
					if (Random.Float() < s.a){
						dmg += Math.round( dmg * s.b );
						b.flair( partner, s, true );
						Sample.INSTANCE.play( Assets.Sounds.HIT, 0.8f, 1.3f );
					}
					break;
				case MARK: {
					//표식: 표시된 적에게 테이머가 더 세게
					Hunted h = Buff.prolong( enemy, Hunted.class, s.b );
					h.bonus = Math.max( h.bonus, s.a );
					h.color = s.tint;
					com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					break;
				}
				case STEAL:
					//소매치기: 맞히면 가끔 금화를 훔쳐 떨어뜨림
					if (Random.Float() < s.a && Dungeon.level != null){
						com.shatteredpixel.shatteredpixeldungeon.items.Heap hp = Dungeon.level.drop(
								new com.shatteredpixel.shatteredpixeldungeon.items.Gold( Random.IntRange( 1, 3 + b.level / 2 ) ), partner.pos );
						if (hp != null && hp.sprite != null) hp.sprite.drop();
						b.flair( partner, s, true );
					}
					break;
				default: break;
			}
		}
		//휩쓸기·베어 가르기: 근접으로 맞히면 곁의 다른 적도 벰 / 연쇄: 가까운 적에게 번짐
		for (Skill s : b.skills){
			if (s.tpl == Tpl.CLEAVE && melee){
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( partner.pos + n );
					if (ch != null && ch != enemy && ch.alignment == Char.Alignment.ENEMY && ch.isAlive()){
						hit( ch, Math.max( 1, Math.round( dmg * s.a ) ), partner );
						if (ch.sprite != null) burst( ch.sprite, s.tint, 3 );
						com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( partner, s, enemy );
					}
				}
			} else if (s.tpl == Tpl.CHAIN && Random.Float() < s.a){
				int jumps = 0;
				for (Mob o : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (jumps >= 2) break;
					if (o == enemy || o.alignment != Char.Alignment.ENEMY || !o.isAlive()) continue;
					if (Dungeon.level.distance( o.pos, enemy.pos ) > 3 || !Dungeon.level.heroFOV[o.pos]) continue;
					hit( o, Math.max( 1, Math.round( dmg * s.b ) ), partner );
					if (o.sprite != null){
						o.sprite.flash();
						burst( o.sprite, s.tint, 4 );
					}
					jumps++;
				}
				if (jumps > 0){
					b.flair( partner, s, true );
					Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.2f );
				}
			}
		}
		//피의 송곳니: 피 흘리는 적에게 더 세게, 피를 빨아 회복
		if (b.has( Skill.BLOOD_FANG ) && enemy.buff( Bleeding.class ) != null){
			dmg += Math.round( dmg * 0.25f );
			heal( partner, Math.round( dmg * 0.12f ) );
		}
		//산성 체액: 산성 점액이 묻은 적에게 더 세게
		if (b.has( Skill.ACID_BODY ) && enemy.buff( Ooze.class ) != null) dmg += Math.round( dmg * 0.25f );
		if (b.has( Skill.BLOOD_KISS ) && Dungeon.hero.isAlive()) heal( Dungeon.hero, Math.round( dmg * 0.1f ) );
		return EvolvedTraits.onHit( b, partner, enemy, dmg, melee );
	}

	//근접 공격이 맞은 뒤 (공격자·방어자 어느 쪽이 동료든)
	public static int afterAttack( Char attacker, Char enemy, int dmg ){
		if (attacker == Dungeon.hero && enemy.alignment == Char.Alignment.ENEMY
				&& Dungeon.hero.hasTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_TACTICS )){
			Buff.prolong( enemy, PackMark.class, 3f );
		}
		Bond b = bond( attacker );
		if (b != null && enemy.alignment != attacker.alignment){
			dmg = onPartnerHit( b, (Mob) attacker, enemy, dmg, Dungeon.level.adjacent( attacker.pos, enemy.pos ) );
		}
		Bond d = bond( enemy );
		if (d != null && attacker.alignment != enemy.alignment){
			float refl = d.sum( Tpl.REFLECT, false ) + (d.has( Skill.IRON_HIDE ) ? 0.2f : 0f);
			if (refl > 0 && dmg > 0 && attacker.isAlive() && Dungeon.level.adjacent( attacker.pos, enemy.pos )){
				attacker.damage( Math.max( 1, Math.round( dmg * refl ) ), enemy );
				for (Skill s : d.skills) if (s.tpl == Tpl.REFLECT && enemy instanceof Mob) com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skillFx( (Mob) enemy, s, attacker );
			}
			if (enemy instanceof Mob) EvolvedTraits.onStruck( d, (Mob) enemy, attacker, dmg );
			//반격: 근접 공격을 받으면 확률로 곧바로 받아침
			for (Skill s : d.skills){
				if (s.tpl == Tpl.COUNTER && enemy instanceof Mob && attacker.isAlive() && enemy.isAlive()
						&& Dungeon.level.adjacent( attacker.pos, enemy.pos ) && Random.Float() < s.a){
					int c = Math.max( 1, Math.round( ((Mob) enemy).damageRoll() * d.dmgMul() * s.b ) );
					attacker.damage( c, enemy );
					if (attacker.sprite != null) attacker.sprite.flash();
					d.flair( (Mob) enemy, s, true );
					break;
				}
			}
		}
		return dmg;
	}

	public static void heal( Char ch, int amount ){
		if (amount <= 0 || !ch.isAlive()) return;
		ch.HP = Math.min( ch.HT, ch.HP + amount );
		if (ch.sprite != null) ch.sprite.showStatus( CharSprite.POSITIVE, Integer.toString( amount ) );
	}

	//동료가 행동하는 중(빔·폭발 등)에 영웅·다른 아군이 다치지 않게
	public static boolean blockFriendlyFire( Char target, Object src ){
		Actor cur = Actor.currentActor();
		if (!(cur instanceof Mob) || cur == target || (((Mob) cur).buff( Bond.class ) == null
				&& ((Mob) cur).buff( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DemonContract.Pact.class ) == null)) return false;
		if (target.alignment != Char.Alignment.ALLY) return false;
		if (src instanceof Char && ((Char) src).alignment == Char.Alignment.ENEMY) return false;
		return true;
	}

	//동료의 원거리 기술·마법 피해도 레벨에 맞게 키움 (근접은 Char.attack 에서 이미 키움)
	//기술 피해는 이미 레벨·강화로 계산해 넣으므로 Char.damage 에서 다시 키우지 않음 (12-22 아침: 두 번 곱해져 200~300이 나오던 것)
	public static boolean RAW = false;
	public static void hit( Char ch, int dmg, Object src ){
		boolean was = RAW;
		RAW = true;
		try { ch.damage( dmg, src ); } finally { RAW = was; }
	}

	public static int scaleIndirect( Char target, int dmg, Object src ){
		if (RAW || MELEE || target.alignment != Char.Alignment.ENEMY) return dmg;
		Actor cur = Actor.currentActor();
		Bond b = cur instanceof Mob ? ((Mob) cur).buff( Bond.class ) : null;
		if (b == null) return dmg;
		if (src instanceof Char && src != cur) return dmg;
		Mob p = (Mob) cur;
		int dist = Dungeon.level.distance( p.pos, target.pos );
		dmg = Math.round( dmg * b.dmgMul() * rangedFactor( b, p, target ) * packHunt( p, target )
				* com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ExplorerTools.edgeFactor( p ) );
		//원거리형 동료는 '맞혔을 때' 기술이 원거리 공격에도 걸림 (붙어서 칠 때는 Char.attack 에서)
		if ((b.kind() == Kind.RANGED || p instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob) && dist >= 2 && !(src instanceof Buff)) dmg = onPartnerHit( b, p, target, dmg, false );
		//악마의 눈 동료의 죽음의 시선: 배율이 겹쳐도 한 번에 너무 세지 않게 (보스에게는 더 낮게)
		if (p instanceof Eye && src instanceof Eye.DeathGaze){
			dmg = Math.min( dmg, eyeBeamCap( b, target ) );
		}
		return dmg;
	}

	//죽음의 시선 한 번의 최대 피해: 30 + 레벨×2 (30레벨 90), 보스에게는 그 60%
	public static int eyeBeamCap( Bond b, Char target ){
		int cap = 30 + 2 * b.level;
		if (target != null && Char.hasProp( target, Char.Property.BOSS )) cap = Math.round( cap * 0.6f );
		return cap;
	}

	//동료가 쓰러지면 죽지 않고 캡슐로 돌아감
	//층 정리 등으로 동료가 destroy 되려 할 때: 캡슐(소환수 책)로 들여보내고 true (지우지 않음)
	public static boolean rescue( Mob m ){
		if (m == null || m.alignment != Char.Alignment.ALLY) return false;
		Bond b = m.buff( Bond.class );
		if (b == null || passing( m )) return false;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null || cap.stored.contains( m )) return false;
		if (m.HP <= 0) m.HP = 1;
		cap.stow( m );
		GLog.i( Messages.get( TamerPartner.class, "rescued", m.name() ) );
		return true;
	}

	public static boolean faint( Mob m, Object cause ){
		Bond b = m.buff( Bond.class );
		if (b == null || passing( m )) return false;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return false;
		//불사의 뼈·결정 재구성: 층마다 한 번, 체력 1로 버팀
		for (Skill s : b.skills){
			if (s.tpl == Tpl.LAST_STAND && b.lastStandDepth != Dungeon.depth){
				b.lastStandDepth = Dungeon.depth;
				m.HP = 1;
				Buff.prolong( m, Steadfast.class, s.b );
				b.flair( m, s, true );
				Sample.INSTANCE.play( Assets.Sounds.BONES, 0.8f, 1.2f );
				return true;
			}
		}
		//죽음의 저주·고철 폭발: 쓰러지면서 곁의 적들에게 피해
		for (Skill s : b.skills){
			if (s.tpl == Tpl.FAINT_BURST){
				int dmg = Math.round( (b.level / 2f + Random.NormalIntRange( 1, Math.max( 1, b.level ) )) * b.skillBonus() * s.a );
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( m.pos + n );
					if (ch != null && ch.alignment == Char.Alignment.ENEMY && ch.isAlive()){
						hit( ch, dmg, m );
						if (ch.sprite != null) burst( ch.sprite, s.tint, 5 );
					}
				}
				if (m.sprite != null) burst( m.sprite, s.tint, 10 );
				if (Dungeon.level.heroFOV[m.pos]) PixelScene.shake( 1, 0.3f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f );
			}
		}
		m.HP = 0;
		if (m.sprite != null && Dungeon.level.heroFOV[m.pos]){
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		GLog.w( Messages.get( TamerPartner.class, "fainted", m.name() ) );
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.say( m, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.FAINT );
		Sample.INSTANCE.play( Assets.Sounds.DEGRADE, 0.7f, 1.2f );
		cap.stow( m );
		return true;
	}

	//쓰러진 적이 '쓰러진 기운'으로 남음 (테이머가 캡슐을 지녔을 때)
	//약해진 적을 캡슐로 잡을 때는 쓰러진 기운을 남기지 않음
	public static boolean SUPPRESS_REMNANT = false;

	public static void onEnemyDeath( Mob m, Object cause ){
		//그림자 손: 동료가 쓰러뜨린 적에게서 30% 확률로 금화를 훔쳐 옴
		Bond kb = cause instanceof Mob ? bond( (Mob) cause ) : null;
		//쓰러뜨렸을 때 터지는 고유 기술 (주워 먹기·광란·연막·삼키기)
		if (kb != null){
			Mob km = (Mob) cause;
			for (Skill s : kb.skills){
				switch (s.tpl){
					case KILL_HEAL:
						heal( km, Math.max( 1, Math.round( km.HT * s.a ) ) );
						kb.flair( km, s, false );
						break;
					case KILL_FRENZY:
						Buff.affect( km, PartnerFrenzy.class ).add( s.a, s.b, s.tint );
						kb.flair( km, s, true );
						break;
					case STEALTH_KILL:
						Buff.affect( km, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility.class, s.b );
						kb.flair( km, s, true );
						break;
					case DEVOUR:
						if (kb.devoured < kb.level * (int) s.b){
							kb.devoured = Math.min( kb.level * (int) s.b, kb.devoured + (int) s.a );
							kb.refreshHT();
							km.HP = Math.min( km.HT, km.HP + (int) s.a );
							kb.flair( km, s, false );
						}
						break;
					default: break;
				}
			}
		}
		EvolvedTraits.onDeath( m, kb == null ? null : (Mob) cause );
		if (kb != null && kb.has( Skill.SHADOW_HAND ) && Random.Int( 10 ) < 3 && Dungeon.level != null){
			com.shatteredpixel.shatteredpixeldungeon.items.Heap h = Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.Gold().random(), m.pos );
			if (h != null && h.sprite != null) h.sprite.drop();
		}
		//무리의 사기 (무리 지휘관): 동료가 적을 쓰러뜨리면 나와 있는 다른 동료들이 체력을 되찾음
		int morale = Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_MORALE );
		if (kb != null && morale > 0){
			for (Mob o : activePartners()){
				if (o != cause && o.HP < o.HT){
					heal( o, Math.max( 1, Math.round( o.HT * 0.04f * morale ) ) );
					if (o.sprite != null) o.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 2 );
				}
			}
		}
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.HuntCall.refund( m );   //테이머 갑옷 능력 '사냥 개시'
		if (SUPPRESS_REMNANT) return;
		if (cause == Chasm.class || Dungeon.hero == null || !Dungeon.hero.isAlive()) return;
		if (TamingCapsule.get() == null || !tamable( m )) return;
		//소환사의 보관함은 잡지 않음 (쓰러진 기운을 남기지 않음)
		if (TamingCapsule.get() instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault) return;
		if (m.getClass() == null || Reflection.newInstance( m.getClass() ) == null) return;
		Class<? extends ChampionEnemy> champ = null;
		for (ChampionEnemy c : m.buffs( ChampionEnemy.class )){ champ = c.getClass(); break; }
		if (com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.HuntCall.onPreyDown( m, champ )) return;
		Remnants.add( m, champ );
	}

	//적의 레벨: 잡았을 때와 같은 기준(층 깊이), 보스는 +2
	public static int enemyLevel( Mob m ){
		int l = Math.max( 1, Dungeon.scalingDepth() );
		if (Char.hasProp( m, Char.Property.BOSS ) || Char.hasProp( m, Char.Property.MINIBOSS )) l += 2;
		return Math.min( MAX_LEVEL + 5, l );
	}

	//동료가 얻는 경험치: 적의 레벨이 높을수록 많고, 동료보다 레벨이 높으면 더, 낮으면 덜 (최소 1)
	public static int expFor( Mob killed, int partnerLevel ){
		int le = enemyLevel( killed );
		float mult = Math.max( 0.25f, Math.min( 2f, 1f + 0.15f * (le - partnerLevel) ) );
		float e = (3f + 1.5f * le) * mult;
		if (Char.hasProp( killed, Char.Property.BOSS )) e *= 3f;
		else if (Char.hasProp( killed, Char.Property.MINIBOSS )) e *= 2f;
		return Math.max( 1, Math.round( e ) );
	}

	//누가 쓰러뜨렸든(테이머·동료·함정) 적이 쓰러지면 나와 있는 동료가 경험치를 얻음. '함께 크기' 특성이면 쉬는 동료도 일부
	public static void shareExp( Mob killed ){
		if (killed.EXP <= 0 && !universal( killed )) return;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return;
		for (Mob p : activePartners()){
			Bond b = bond( p );
			if (b != null && b.level < MAX_LEVEL){
				int e = expFor( killed, b.level );
				if (p.sprite != null && p.sprite.visible){
					p.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( e ), com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText.EXPERIENCE );
				}
				b.gainExp( e );
			}
		}
		int share = Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.SHARED_GROWTH );
		if (share > 0){
			for (Mob m : cap.stored){
				Bond sb = m.buff( Bond.class );
				if (sb != null && sb.level < MAX_LEVEL) sb.gainExp( Math.max( 1, Math.round( expFor( killed, sb.level ) * (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero ) ? 0.15f : 0.25f) * share ) ) );
			}
		}
	}

	//테이머의 도시락: 음식을 먹으면 나와 있는 동료(없으면 캡슐 안 동료 모두)가 체력을 되찾음
	public static void onFoodEaten( Hero hero ){
		int pts = hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.TAMERS_MEAL );
		if (pts <= 0) return;
		float pct = com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( hero ) ? (pts >= 2 ? 0.18f : 0.1f) : (pts >= 2 ? 0.35f : 0.2f);
		ArrayList<Mob> out = activePartners();
		if (!out.isEmpty()){
			for (Mob p : out){
				heal( p, Math.round( p.HT * pct ) );
				if (p.sprite != null) p.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 3 );
			}
		} else {
			TamingCapsule cap = TamingCapsule.get();
			if (cap != null) for (Mob m : cap.stored) m.HP = Math.min( m.HT, m.HP + Math.round( m.HT * pct ) );
		}
	}

	//협공: 테이머가 친 적에게 표식, 동료가 그 적을 치면 더 아픔
	// ───────────────────────── 고유 기술의 효과 ─────────────────────────

	//기술 빛깔의 작은 파편
	public static void burst( com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite sp, final int color, int n ){
		if (sp == null || sp.parent == null) return;
		sp.emitter().burst( new com.watabou.noosa.particles.Emitter.Factory(){
			@Override
			public void emit( com.watabou.noosa.particles.Emitter emitter, int index, float x, float y ){
				com.watabou.noosa.particles.PixelParticle.Shrinking pp =
						(com.watabou.noosa.particles.PixelParticle.Shrinking) emitter.recycle(
								com.watabou.noosa.particles.PixelParticle.Shrinking.class );
				pp.reset( x, y, color, 3, Random.Float( 0.4f, 0.8f ) );
				pp.speed.polar( Random.Float( 6.283f ), Random.Float( 16, 40 ) );
			}
		}, n );
	}

	//표식 (사냥 표식·응시 표식): 테이머가 이 적을 칠 때 피해가 늚
	public static class Hunted extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff {
		{ type = buffType.NEGATIVE; announced = false; }
		public float bonus = 0.25f;
		public int color = 0xE06040;
		@Override public int icon(){ return BuffIndicator.MARK; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( color ); }
		@Override public String name(){ return Messages.get( TamerPartner.class, "hunted_name" ); }
		@Override public String desc(){ return Messages.get( TamerPartner.class, "hunted_desc", Math.round( bonus * 100 ), dispTurns() ); }
		@Override
		public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "bonus", bonus ); b.put( "color", color ); }
		@Override
		public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); bonus = b.getFloat( "bonus" ); color = b.getInt( "color" ); }
	}

	//광란: 쓰러뜨릴 때마다 공격력이 쌓임 (최대 3겹)
	public static class PartnerFrenzy extends Buff {
		{ type = buffType.POSITIVE; }
		int stacks; float per; int left; int color = 0xFF7030;
		public void add( float per, float turns, int color ){
			this.per = per; this.color = color;
			stacks = Math.min( 3, stacks + 1 );
			left = (int) turns;
		}
		float bonus(){ return per * stacks; }
		@Override
		public boolean act(){
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}
		@Override public int icon(){ return BuffIndicator.RAGE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( color ); }
		@Override public String iconTextDisplay(){ return Integer.toString( stacks ); }
		@Override public String name(){ return Messages.get( TamerPartner.class, "frenzy_name" ); }
		@Override public String desc(){ return Messages.get( TamerPartner.class, "frenzy_desc", Math.round( bonus() * 100 ), left ); }
		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b ); b.put( "stacks", stacks ); b.put( "per", per ); b.put( "left", left ); b.put( "color", color );
		}
		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b ); stacks = b.getInt( "stacks" ); per = b.getFloat( "per" ); left = b.getInt( "left" ); color = b.getInt( "color" );
		}
	}

	//불사의 뼈·결정 재구성: 버티는 동안 피해를 받지 않음
	public static class Steadfast extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		@Override public int icon(){ return BuffIndicator.ANKH; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0xE8E0C8 ); }
		@Override public String name(){ return Messages.get( TamerPartner.class, "steadfast_name" ); }
		@Override public String desc(){ return Messages.get( TamerPartner.class, "steadfast_desc", dispTurns() ); }
	}

	//불러낸 몬스터: 시간이 다 되면 흩어짐
	public static class Minion extends Buff {
		{ type = buffType.NEUTRAL; }
		int left;
		//편은 저장되지 않으므로, 이어 하기를 했을 때 불러낸 몬스터가 적으로 돌아서지 않게 여기서 다시 정함
		@Override
		public boolean attachTo( Char target ){
			if (!super.attachTo( target )) return false;
			if (target instanceof Mob){
				target.alignment = Char.Alignment.ALLY;
				((Mob) target).EXP = 0;
				((Mob) target).lootChance = 0;
			}
			return true;
		}
		public void set( int turns ){ left = turns; }
		@Override
		public boolean act(){
			if (--left <= 0 && target.isAlive()){
				if (target.sprite != null) target.sprite.emitter().burst( Speck.factory( Speck.WOOL ), 4 );
				Char body = target;
				body.die( null );
				if (body.isAlive()) body.die( null );   //한 번 되살아나는 몬스터도 시간이 다 되면 사라짐
				return true;
			}
			spend( TICK );
			return true;
		}
		@Override
		public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override
		public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}

	public static class PackMark extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff {
		{ type = buffType.NEGATIVE; }
	}

	//곁을 지키는 유대: 테이머와 동료가 2칸 안에 있으면 둘 다 받는 피해가 줄어듦
	public static int guard( Char target, int dmg ){
		if (dmg <= 0 || Dungeon.hero == null) return dmg;
		Bond tb = bond( target );
		//불사의 뼈·결정 재구성으로 버티는 동안은 피해를 받지 않음
		if (tb != null && target.buff( Steadfast.class ) != null) return 0;
		//날쌘 날갯짓: 맞으면 잠깐 빨라짐
		if (tb != null && target instanceof Mob){
			for (Skill s : tb.skills){
				if (s.tpl == Tpl.HASTE_ON_HIT && tb.ready( s )){
					Buff.prolong( target, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ExplorerTools.Sprint.class, s.b );
					tb.use( s );
					tb.flair( (Mob) target, s, true );
				}
			}
		}
		//혼돈의 장막: 받는 피해를 20% 확률로 흘려보냄
		if (tb != null && tb.has( Skill.CHAOS_TOUCH ) && Random.Int( 5 ) == 0){
			if (target.sprite != null && target.sprite.parent != null){
				target.sprite.showStatus( CharSprite.POSITIVE, Messages.get( TamerPartner.class, "fx_chaos" ) );
			}
			return 0;
		}
		if (tb != null){
			float red = tb.sum( Tpl.DMG_REDUCE, false );
			if (red > 0) dmg = Math.max( 1, Math.round( dmg * (1f - Math.min( 0.5f, red )) ) );
		}
		dmg = EvolvedTraits.guard( target, tb, dmg );
		//굳건한 방진(지휘관): 방어 지시 중인 동료 -10%/점, 그 동료가 곁에 있으면 테이머 -5%/점
		int sg = Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.STEADY_GUARD );
		if (sg > 0){
			if (tb != null && tb.order == ORDER_GUARD){
				dmg = Math.max( 1, Math.round( dmg * (1f - 0.1f * sg) ) );
			} else if (target == Dungeon.hero){
				for (Mob p : activePartners()){
					Bond pb = bond( p );
					if (pb != null && pb.order == ORDER_GUARD && Dungeon.level.adjacent( p.pos, target.pos )){
						dmg = Math.max( 1, Math.round( dmg * (1f - 0.05f * sg) ) );
						break;
					}
				}
			}
		}
		int pts = Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.BOND_GUARD );
		if (pts <= 0) return dmg;
		if (target != Dungeon.hero && bond( target ) == null) return dmg;
		for (Mob p : activePartners()){
			if ((target == Dungeon.hero || target == p) && Dungeon.level.distance( p.pos, Dungeon.hero.pos ) <= 2){
				if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero )) return Math.round( dmg * (pts >= 2 ? 0.92f : 0.96f) );
				return Math.round( dmg * (pts >= 2 ? 0.85f : 0.92f) );
			}
		}
		return dmg;
	}

	// ───────────────────────── 쓰러진 기운 (영웅에 붙어 층마다 관리) ─────────────────────────

	public static class Remnants extends Buff {

		{
			revivePersists = true;
		}

		public static class Entry {
			public int cell, level, left;
			public String cls, champ;
			public boolean rare, golden;
			//석상이 들고 있던 무기·갑옷 (잡으면 그대로 지님)
			public Bundle gear;
			Image ghost;
		}

		public final ArrayList<Entry> list = new ArrayList<>();
		int depth = -1, branch = -1;

		public static Remnants get(){
			if (Dungeon.hero == null) return null;
			return Buff.affect( Dungeon.hero, Remnants.class );
		}

		public static void add( Mob m, Class<? extends ChampionEnemy> champ ){
			Remnants r = get();
			if (r == null) return;
			r.checkFloor();
			for (Entry e : r.list.toArray( new Entry[0] )){
				if (e.cell == m.pos) r.remove( e );
			}
			Entry e = new Entry();
			e.cell = m.pos;
			e.cls = m.getClass().getName();
			e.level = wildLevel( Dungeon.depth );
			e.left = 6 + 3 * Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.CAPTURE_SENSE );
			e.rare = isRare( m.getClass() ) || champ != null;
			e.golden = !e.rare && Random.Float() < 0.02f * Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.RARE_HUNTER );
			e.champ = champ == null ? null : champ.getName();
			e.gear = gearOf( m );
			r.list.add( e );
			r.showGhost( e );
			if (Dungeon.level.heroFOV[m.pos]){
				GLog.i( Messages.get( TamerPartner.class, e.golden ? "remnant_golden" : e.rare ? "remnant_rare" : e.champ != null ? "remnant_champ" : "remnant", m.name() ) );
			}
		}

		void checkFloor(){
			if (depth != Dungeon.depth || branch != Dungeon.branch){
				for (Entry e : list) hideGhost( e );
				list.clear();
				depth = Dungeon.depth;
				branch = Dungeon.branch;
			}
		}

		public Entry at( int cell ){
			checkFloor();
			for (Entry e : list) if (e.cell == cell) return e;
			return null;
		}

		public boolean anyVisible(){
			checkFloor();
			for (Entry e : list) if (Dungeon.level.heroFOV[e.cell]) return true;
			return false;
		}

		public void remove( Entry e ){
			hideGhost( e );
			list.remove( e );
		}

		void showGhost( Entry e ){
			if (e.ghost != null || !(Game.scene() instanceof GameScene)) return;
			try {
				Mob m = (Mob) Reflection.newInstance( Class.forName( e.cls ) );
				if (m == null) return;
				CharSprite s = m.sprite();
				s.idle();
				Ghost g = new Ghost( s, e.cell, e.rare || e.golden );
				e.ghost = g;
				GameScene.effect( g );
			} catch (Exception ignored){}
		}

		void hideGhost( Entry e ){
			if (e.ghost instanceof Ghost) ((Ghost) e.ghost).fadeOut();
			else if (e.ghost != null) e.ghost.killAndErase();
			e.ghost = null;
		}

		@Override
		public boolean act(){
			checkFloor();
			for (Entry e : list.toArray( new Entry[0] )){
				if (e.ghost == null) showGhost( e );
				if (--e.left <= 0) remove( e );
			}
			//캡슐 안의 동료는 쉬면서 체력을 되찾음
			TamingCapsule cap = TamingCapsule.get();
			//(소환사는 SummonVault.VaultRest가 돌림 — 두 번 돌지 않게)
			if (cap != null && !(cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault)) cap.restTick();
			spend( TICK );
			return true;
		}

		private static final String CELLS = "cells", LEVELS = "levels", LEFTS = "lefts", CLASSES = "classes", CHAMPS = "champs",
				RARES = "rares", DEPTH = "depth", BRANCH = "branch";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			int n = list.size();
			int[] cells = new int[n], levels = new int[n], lefts = new int[n];
			String[] classes = new String[n], champs = new String[n];
			boolean[] rares = new boolean[n], goldens = new boolean[n];
			for (int i = 0; i < n; i++){
				Entry e = list.get( i );
				cells[i] = e.cell; levels[i] = e.level; lefts[i] = e.left; classes[i] = e.cls; champs[i] = e.champ == null ? "" : e.champ; rares[i] = e.rare; goldens[i] = e.golden;
				if (e.gear != null) bundle.put( "gear_" + i, e.gear );
			}
			bundle.put( CELLS, cells ); bundle.put( LEVELS, levels ); bundle.put( LEFTS, lefts );
			bundle.put( CLASSES, classes ); bundle.put( CHAMPS, champs ); bundle.put( RARES, rares ); bundle.put( "goldens", goldens );
			bundle.put( DEPTH, depth ); bundle.put( BRANCH, branch );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			list.clear();
			if (bundle.contains( CELLS )){
				int[] cells = bundle.getIntArray( CELLS ), levels = bundle.getIntArray( LEVELS ), lefts = bundle.getIntArray( LEFTS );
				String[] classes = bundle.getStringArray( CLASSES ), champs = bundle.getStringArray( CHAMPS );
				boolean[] rares = bundle.getBooleanArray( RARES );
				boolean[] goldens = bundle.contains( "goldens" ) ? bundle.getBooleanArray( "goldens" ) : new boolean[cells.length];
				for (int i = 0; i < cells.length; i++){
					Entry e = new Entry();
					e.cell = cells[i]; e.level = levels[i]; e.left = lefts[i]; e.cls = classes[i];
					e.champ = champs[i].isEmpty() ? null : champs[i]; e.rare = rares[i]; e.golden = goldens[i];
					if (bundle.contains( "gear_" + i )) e.gear = bundle.getBundle( "gear_" + i );
					list.add( e );
				}
			}
			depth = bundle.getInt( DEPTH );
			branch = bundle.getInt( BRANCH );
		}
	}

	//동료 표시: 머리 위에 떠 있는 작은 테이밍 캡슐 (스프라이트를 따라다님)
	public static class Mark extends com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite {
		private final CharSprite owner;
		private float time = Random.Float( 3f );
		public Mark( CharSprite owner ){
			super( com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.TAMING_CAPSULE );
			this.owner = owner;
			scale.set( 0.5f );
		}
		@Override
		public void update(){
			super.update();
			if (owner == null || owner.parent == null || owner.ch == null || !owner.ch.isAlive()){
				killAndErase();
				return;
			}
			time += Game.elapsed;
			visible = owner.visible;
			x = owner.x + (owner.width() - width()) / 2f;
			y = owner.bodyTop() - height() - 1f - (float) Math.abs( Math.sin( time * 2.5f ) );
		}
	}

	//쓰러진 기운: 몬스터 모습이 희미하게 남아 일렁임 (희귀하면 금빛)
	public static class Ghost extends Image {

		private float time = Random.Float( 6f );
		private boolean fading = false;
		private final float baseY;

		public Ghost( Image src, int cell, boolean rare ){
			super( src );
			int w = Dungeon.level.width();
			x = (cell % w) * DungeonTilemap.SIZE + (DungeonTilemap.SIZE - width) / 2f;
			y = baseY = (cell / w) * DungeonTilemap.SIZE + DungeonTilemap.SIZE - height;
			if (rare) hardlight( 1f, 0.85f, 0.4f );
			else hardlight( 0.65f, 0.85f, 1f );
			alpha( 0.55f );
		}

		public void fadeOut(){
			fading = true;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (fading){
				alpha( alpha() - Game.elapsed * 2f );
				y -= Game.elapsed * 6f;
				if (alpha() <= 0) killAndErase();
				return;
			}
			alpha( 0.4f + 0.18f * (float) Math.sin( time * 3f ) );
			y = baseY - 1f - (float) Math.sin( time * 2f );
			int cell = (int) ((baseY + height) / DungeonTilemap.SIZE - 1) * Dungeon.level.width() + (int) ((x + width / 2f) / DungeonTilemap.SIZE);
			visible = cell >= 0 && cell < Dungeon.level.length() && Dungeon.level.heroFOV[cell];
		}
	}
}
