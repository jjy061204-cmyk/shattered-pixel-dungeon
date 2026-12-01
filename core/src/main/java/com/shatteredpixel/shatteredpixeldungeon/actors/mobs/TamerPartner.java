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
	public enum Kind { MELEE, RANGED, SPECIAL }

	//기술의 효과 틀 (기술은 틀 + 수치로 정의됨)
	public enum Tpl { STAT_ACC, STAT_EVA, STAT_DR, STAT_HP, ON_HIT, HIT_HEAL, HIT_EXTRA, LOW_HP_DMG, REFLECT, DMG_REDUCE,
		KNOCK, PULSE_DEBUFF, PULSE_DAMAGE, DASH, HEAL_SELF, HEAL_ALLY, BARRIER, BLINK, PULL, REGEN, RANGED_BONUS, BARRAGE,
		TAUNT, BONUS_VS, SPECIAL }

	private static final int M_ = 0xFF8A6A, D_ = 0x8AC8FF, H_ = 0x8AF08A, S_ = 0xC8A0FF, R_ = 0xFFC86A, U_ = 0xFFFFFF, G_ = 0xFFD84A;

	public enum Skill {
		// ── 근접형 일반 기술
		TACKLE( 1, 1, Tpl.KNOCK, 0.6f, 0, 6, null, BuffIndicator.DUEL_BRAWL, M_ ),
		HARDEN( 1, 1, Tpl.STAT_DR, 2, 4, 0, null, BuffIndicator.ARMOR, D_ ),
		FANG( 4, 2, Tpl.ON_HIT, 0.3f, 0, 0, Bleeding.class, BuffIndicator.BLEEDING, M_ ),
		CHARGE( 8, 2, Tpl.DASH, 4, 1.3f, 12, null, BuffIndicator.MOMENTUM, M_ ),
		THORNS( 12, 2, Tpl.REFLECT, 0.25f, 0, 0, null, BuffIndicator.THORNS, D_ ),
		DRAIN( 16, 3, Tpl.HIT_HEAL, 0.15f, 0, 0, null, BuffIndicator.HEART, H_ ),
		FRENZY( 18, 3, Tpl.LOW_HP_DMG, 0.35f, 0, 0, null, BuffIndicator.RAGE, M_ ),
		QUAKE( 22, 3, Tpl.PULSE_DAMAGE, 1, 1f, 18, Paralysis.class, BuffIndicator.DAZE, M_ ),
		// ── 원거리형 일반 기술
		FOCUS( 1, 1, Tpl.STAT_ACC, 3, 3, 0, null, BuffIndicator.TARGETED, R_ ),
		AGILITY( 1, 1, Tpl.STAT_EVA, 3, 3, 0, null, BuffIndicator.DUEL_EVASIVE, D_ ),
		MARKSMAN( 4, 2, Tpl.RANGED_BONUS, 0.3f, 3, 0, null, BuffIndicator.MARK, R_ ),
		RECOVER( 6, 2, Tpl.HEAL_SELF, 0.4f, 0.35f, 30, null, BuffIndicator.HEALING, H_ ),
		BARRAGE( 8, 2, Tpl.BARRAGE, 1.6f, 0, 8, null, BuffIndicator.THROWN_WEP, R_ ),
		SHIELD( 12, 2, Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.ARMOR, S_ ),
		VULN_SHOT( 16, 3, Tpl.ON_HIT, 0.3f, 3, 0, Vulnerable.class, BuffIndicator.VULNERABLE, R_ ),
		// ── 특수형 일반 기술
		HOWL( 1, 1, Tpl.PULSE_DEBUFF, 3, 6, 20, Weakness.class, BuffIndicator.TERROR, S_ ),
		MEND( 6, 2, Tpl.HEAL_ALLY, 0.15f, 0, 20, null, BuffIndicator.HERB_HEALING, H_ ),
		SNARE( 10, 2, Tpl.PULSE_DEBUFF, 2, 4, 15, Cripple.class, BuffIndicator.CRIPPLE, S_ ),
		HEX_AURA( 14, 2, Tpl.PULSE_DEBUFF, 3, 5, 18, Hex.class, BuffIndicator.HEX, S_ ),

		// ── 몬스터마다 고유한 기술 (종마다 3개, 레벨 5·12·20). 원래 몬스터가 지닌 능력과 겹치지 않게 고름
		RAT_GNAW( Tpl.ON_HIT, 0.3f, 3, 0, Vulnerable.class, BuffIndicator.VULNERABLE ),
		RAT_SCURRY( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.HASTE ),
		RAT_TENACITY( Tpl.REGEN, 3, 0, 0, null, BuffIndicator.HERB_HEALING ),
		SNAKE_VENOM( Tpl.ON_HIT, 0.4f, 0, 0, Poison.class, BuffIndicator.POISON ),
		SNAKE_COIL( Tpl.DMG_REDUCE, 0.12f, 0, 0, null, BuffIndicator.BARKSKIN ),
		SNAKE_STRIKE( Tpl.HIT_EXTRA, 0.25f, 0.8f, 0, null, BuffIndicator.PREPARATION ),
		GNOLL_SPEAR( Tpl.HIT_EXTRA, 0.3f, 0.5f, 0, null, BuffIndicator.WEAPON ),
		GNOLL_YELL( Tpl.PULSE_DEBUFF, 2, 3, 25, Terror.class, BuffIndicator.TERROR ),
		GNOLL_HIDE( Tpl.STAT_HP, 0.15f, 0, 0, null, BuffIndicator.BARKSKIN ),
		CRAB_REGROW( Tpl.REGEN, 3, 0, 0, null, BuffIndicator.HERB_HEALING ),
		CRAB_PINCH( Tpl.ON_HIT, 0.4f, 3, 0, Cripple.class, BuffIndicator.CRIPPLE ),
		CRAB_SIDESTEP( Tpl.STAT_EVA, 3, 4, 0, null, BuffIndicator.DUEL_EVASIVE ),
		SLIME_GEL( Tpl.STAT_HP, 0.2f, 0, 0, null, BuffIndicator.OOZE ),
		SLIME_SPRAY( Tpl.PULSE_DEBUFF, 1, 3, 12, Cripple.class, BuffIndicator.CRIPPLE ),
		SLIME_REFORM( Tpl.REGEN, 2, 0, 0, null, BuffIndicator.HERB_HEALING ),
		SKEL_RATTLE( Tpl.PULSE_DEBUFF, 2, 3, 20, Terror.class, BuffIndicator.TERROR ),
		SKEL_UNDYING( Tpl.DMG_REDUCE, 0.1f, 0, 0, null, BuffIndicator.ANKH ),
		SKEL_CRUSH( Tpl.ON_HIT, 0.3f, 3, 0, Vulnerable.class, BuffIndicator.VULNERABLE ),
		THIEF_NIMBLE( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.HASTE ),
		THIEF_FEINT( Tpl.ON_HIT, 0.3f, 2, 0, Vertigo.class, BuffIndicator.VERTIGO ),
		THIEF_STAB( Tpl.HIT_EXTRA, 0.25f, 0.7f, 0, null, BuffIndicator.PREPARATION ),
		DM100_POWER( Tpl.RANGED_BONUS, 0.25f, 1, 0, null, BuffIndicator.RECHARGING ),
		DM100_SURGE( Tpl.ON_HIT, 0.15f, 1, 0, Paralysis.class, BuffIndicator.PARALYSIS ),
		DM100_CIRCUIT( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.LIGHT_SHIELD ),
		GUARD_TAUNT( Tpl.TAUNT, 4, 0, 15, null, BuffIndicator.CHALLENGE ),
		GUARD_STANCE( Tpl.STAT_DR, 3, 3, 0, null, BuffIndicator.ARMOR ),
		GUARD_PRESS( Tpl.ON_HIT, 0.15f, 1, 0, Paralysis.class, BuffIndicator.DAZE ),
		BAT_ECHO( Tpl.STAT_ACC, 4, 3, 0, null, BuffIndicator.MIND_VISION ),
		BAT_WINGS( Tpl.STAT_EVA, 5, 3, 0, null, BuffIndicator.LEVITATION ),
		BAT_SONIC( Tpl.PULSE_DEBUFF, 2, 3, 18, Vertigo.class, BuffIndicator.VERTIGO ),
		BRUTE_MENACE( Tpl.ON_HIT, 0.2f, 3, 0, Terror.class, BuffIndicator.TERROR ),
		BRUTE_STOMP( Tpl.KNOCK, 0.7f, 0, 8, null, BuffIndicator.DUEL_BRAWL ),
		BRUTE_MUSCLE( Tpl.STAT_HP, 0.2f, 0, 0, null, BuffIndicator.BARKSKIN ),
		SHAMAN_FOCUS( Tpl.RANGED_BONUS, 0.25f, 1, 0, null, BuffIndicator.WAND ),
		SHAMAN_CHANT( Tpl.PULSE_DEBUFF, 2, 3, 18, Vertigo.class, BuffIndicator.VERTIGO ),
		SHAMAN_VEIL( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.INVISIBLE ),
		SPIN_SILK( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.ROOTS ),
		SPIN_PREY( Tpl.BONUS_VS, 0.3f, 0, 0, Poison.class, BuffIndicator.POISON ),
		SPIN_AMBUSH( Tpl.HIT_EXTRA, 0.25f, 0.7f, 0, null, BuffIndicator.PREPARATION ),
		DM200_PLATE( Tpl.STAT_DR, 4, 3, 0, null, BuffIndicator.ARMOR ),
		DM200_REPAIR( Tpl.HEAL_SELF, 0.4f, 0.3f, 30, null, BuffIndicator.HEALING ),
		DM200_RAM( Tpl.DASH, 4, 1.3f, 14, null, BuffIndicator.MOMENTUM ),
		ELEM_BURST( Tpl.PULSE_DAMAGE, 1, 0.9f, 15, null, BuffIndicator.FIRE ),
		ELEM_ARMOR( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.LIGHT_SHIELD ),
		ELEM_SPARK( Tpl.HIT_EXTRA, 0.3f, 0.5f, 0, null, BuffIndicator.WAND ),
		MONK_PRESSURE( Tpl.ON_HIT, 0.12f, 1, 0, Paralysis.class, BuffIndicator.DAZE ),
		MONK_IRON( Tpl.STAT_DR, 2, 4, 0, null, BuffIndicator.ARMOR ),
		MONK_MEDITATE( Tpl.HEAL_SELF, 0.5f, 0.3f, 25, null, BuffIndicator.MONK_ENERGY ),
		WARLOCK_HEX( Tpl.ON_HIT, 0.3f, 4, 0, Hex.class, BuffIndicator.HEX ),
		WARLOCK_SIPHON( Tpl.HIT_HEAL, 0.15f, 0, 0, null, BuffIndicator.HEART ),
		WARLOCK_SHROUD( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.SHADOWS ),
		GOLEM_GUARD( Tpl.TAUNT, 4, 0, 15, null, BuffIndicator.CHALLENGE ),
		GOLEM_STONE( Tpl.DMG_REDUCE, 0.2f, 0, 0, null, BuffIndicator.BARKSKIN ),
		GOLEM_SLAM( Tpl.PULSE_DAMAGE, 1, 1f, 15, Paralysis.class, BuffIndicator.DAZE ),
		SUCC_ADORE( Tpl.BONUS_VS, 0.35f, 0, 0, Charm.class, BuffIndicator.HEART ),
		SUCC_DANCE( Tpl.PULSE_DEBUFF, 2, 3, 18, Vertigo.class, BuffIndicator.VERTIGO ),
		SUCC_VEIL( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.INVISIBLE ),
		EYE_PIERCE( Tpl.RANGED_BONUS, 0.3f, 3, 0, null, BuffIndicator.MIND_VISION ),
		EYE_DREAD( Tpl.PULSE_DEBUFF, 3, 3, 20, Terror.class, BuffIndicator.TERROR ),
		EYE_GAZE( Tpl.STAT_ACC, 5, 3, 0, null, BuffIndicator.FORESIGHT ),
		SCORP_STING( Tpl.ON_HIT, 0.4f, 0, 0, Poison.class, BuffIndicator.POISON ),
		SCORP_CARAPACE( Tpl.STAT_DR, 3, 3, 0, null, BuffIndicator.ARMOR ),
		SCORP_SNIPE( Tpl.RANGED_BONUS, 0.3f, 3, 0, null, BuffIndicator.MARK ),
		RIP_HUNT( Tpl.BONUS_VS, 0.35f, 0, 0, Bleeding.class, BuffIndicator.BLEEDING ),
		RIP_HIDE( Tpl.STAT_DR, 3, 3, 0, null, BuffIndicator.ARMOR ),
		RIP_FURY( Tpl.LOW_HP_DMG, 0.4f, 0, 0, null, BuffIndicator.RAGE ),
		SCOUT_STEP( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.HASTE ),
		SCOUT_AMBUSH( Tpl.HIT_EXTRA, 0.3f, 0.6f, 0, null, BuffIndicator.PREPARATION ),
		SCOUT_CHASE( Tpl.DASH, 4, 1.2f, 12, null, BuffIndicator.MOMENTUM ),
		JAV_PRACTICE( Tpl.RANGED_BONUS, 0.25f, 2, 0, null, BuffIndicator.THROWN_WEP ),
		JAV_PIERCE( Tpl.ON_HIT, 0.35f, 0, 0, Bleeding.class, BuffIndicator.BLEEDING ),
		JAV_DISTANCE( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.DUEL_EVASIVE ),
		SCRAP_SPIKES( Tpl.REFLECT, 0.2f, 0, 0, null, BuffIndicator.THORNS ),
		SCRAP_SWING( Tpl.KNOCK, 0.7f, 0, 8, null, BuffIndicator.DUEL_BRAWL ),
		SCRAP_HIDE( Tpl.STAT_HP, 0.15f, 0, 0, null, BuffIndicator.BARKSKIN ),
		CENT_FORMATION( Tpl.STAT_DR, 3, 3, 0, null, BuffIndicator.ARMOR ),
		CENT_ORDER( Tpl.DASH, 4, 1.3f, 12, null, BuffIndicator.MOMENTUM ),
		CENT_WARCRY( Tpl.PULSE_DEBUFF, 3, 5, 20, Weakness.class, BuffIndicator.CHALLENGE ),
		KNIGHT_VALOR( Tpl.TAUNT, 4, 0, 15, null, BuffIndicator.CHALLENGE ),
		KNIGHT_CHARGE( Tpl.DASH, 4, 1.4f, 12, null, BuffIndicator.MOMENTUM ),
		KNIGHT_BLADE( Tpl.HIT_EXTRA, 0.3f, 0.5f, 0, null, BuffIndicator.WEAPON ),
		BRIDE_GRACE( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.DUEL_EVASIVE ),
		BRIDE_ADORE( Tpl.BONUS_VS, 0.35f, 0, 0, Charm.class, BuffIndicator.HEART ),
		BRIDE_VEIL( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.SHADOWS ),
		STATUE_GUARD( Tpl.TAUNT, 4, 0, 15, null, BuffIndicator.CHALLENGE ),
		STATUE_STONE( Tpl.DMG_REDUCE, 0.15f, 0, 0, null, BuffIndicator.BARKSKIN ),
		STATUE_SMITE( Tpl.HIT_EXTRA, 0.3f, 0.6f, 0, null, BuffIndicator.WEAPON ),
		MIMIC_GULP( Tpl.HIT_HEAL, 0.2f, 0, 0, null, BuffIndicator.HEART ),
		MIMIC_LID( Tpl.BARRIER, 0.25f, 0, 25, null, BuffIndicator.ARMOR ),
		MIMIC_SNAP( Tpl.HIT_EXTRA, 0.25f, 0.8f, 0, null, BuffIndicator.PREPARATION ),
		WRAITH_CHILL( Tpl.ON_HIT, 0.3f, 3, 0, Chill.class, BuffIndicator.FROST ),
		WRAITH_WAIL( Tpl.PULSE_DEBUFF, 2, 3, 20, Terror.class, BuffIndicator.TERROR ),
		WRAITH_SIPHON( Tpl.HIT_HEAL, 0.2f, 0, 0, null, BuffIndicator.HEART ),
		PIR_BITE( Tpl.ON_HIT, 0.35f, 0, 0, Bleeding.class, BuffIndicator.BLEEDING ),
		PIR_FRENZY( Tpl.BONUS_VS, 0.3f, 0, 0, Bleeding.class, BuffIndicator.RAGE ),
		PIR_SCALES( Tpl.STAT_DR, 2, 4, 0, null, BuffIndicator.ARMOR ),
		CG_SHARDS( Tpl.PULSE_DAMAGE, 1, 0.8f, 15, null, BuffIndicator.PINCUSHION ),
		CG_WARD( Tpl.TAUNT, 4, 0, 15, null, BuffIndicator.CHALLENGE ),
		CG_MIRROR( Tpl.REFLECT, 0.25f, 0, 0, null, BuffIndicator.THORNS ),
		CW_PRISM( Tpl.RANGED_BONUS, 0.25f, 2, 0, null, BuffIndicator.LIGHT ),
		CW_FLASH( Tpl.ON_HIT, 0.25f, 2, 0, Blindness.class, BuffIndicator.BLINDNESS ),
		CW_GLOW( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.LIGHT_SHIELD ),
		GG_BRACE( Tpl.STAT_DR, 3, 3, 0, null, BuffIndicator.ARMOR ),
		GG_THRUST( Tpl.HIT_EXTRA, 0.3f, 0.5f, 0, null, BuffIndicator.WEAPON ),
		GG_SHOUT( Tpl.PULSE_DEBUFF, 2, 4, 20, Weakness.class, BuffIndicator.WEAKNESS ),
		SAP_TREMOR( Tpl.PULSE_DAMAGE, 1, 0.9f, 15, Cripple.class, BuffIndicator.DAZE ),
		SAP_TOUGH( Tpl.STAT_HP, 0.15f, 0, 0, null, BuffIndicator.BARKSKIN ),
		SAP_PICK( Tpl.ON_HIT, 0.3f, 3, 0, Vulnerable.class, BuffIndicator.VULNERABLE ),
		GEN_M_SMASH( Tpl.HIT_EXTRA, 0.3f, 0.5f, 0, null, BuffIndicator.WEAPON ),
		GEN_M_GRIT( Tpl.LOW_HP_DMG, 0.3f, 0, 0, null, BuffIndicator.RAGE ),
		GEN_M_TOUGH( Tpl.STAT_HP, 0.15f, 0, 0, null, BuffIndicator.BARKSKIN ),
		GEN_R_AIM( Tpl.RANGED_BONUS, 0.25f, 2, 0, null, BuffIndicator.MARK ),
		GEN_R_HARASS( Tpl.ON_HIT, 0.3f, 3, 0, Cripple.class, BuffIndicator.CRIPPLE ),
		GEN_R_GUARD( Tpl.BARRIER, 0.2f, 0, 25, null, BuffIndicator.LIGHT_SHIELD ),
		GEN_S_CONFUSE( Tpl.PULSE_DEBUFF, 2, 3, 18, Vertigo.class, BuffIndicator.VERTIGO ),
		GEN_S_MEND( Tpl.HEAL_SELF, 0.4f, 0.3f, 25, null, BuffIndicator.HEALING ),
		GEN_S_DODGE( Tpl.STAT_EVA, 4, 3, 0, null, BuffIndicator.DUEL_EVASIVE ),

		//희귀 몬스터 전용 기술 (잡을 때부터 지니고 있고 가르칠 수 없음)
		BLOOD_FANG( BuffIndicator.BLEEDING ), IRON_HIDE( BuffIndicator.BARKSKIN ), ACID_BODY( BuffIndicator.OOZE ),
		SHADOW_HAND( BuffIndicator.SHADOWS ), EXILE_WILL( BuffIndicator.HERB_HEALING ), FLURRY( BuffIndicator.COMBO ),
		CORRODE( BuffIndicator.POISON ), CHAOS_TOUCH( BuffIndicator.WAND ), BLOOD_KISS( BuffIndicator.HEART ),
		COMMAND( BuffIndicator.CHALLENGE ), CHAMPION( BuffIndicator.CORRUPT );

		public final int minLevel, cost, cd, icon, tint;
		public final Tpl tpl;
		public final float a, b;
		public final Class<? extends Buff> buff;
		public final boolean exclusive, unique;

		//일반 기술
		Skill( int minLevel, int cost, Tpl tpl, float a, float b, int cd, Class<? extends Buff> buff, int icon, int tint ){
			this.minLevel = minLevel; this.cost = cost; this.tpl = tpl; this.a = a; this.b = b; this.cd = cd; this.buff = buff;
			this.icon = icon; this.tint = tint; this.exclusive = false; this.unique = false;
		}
		//고유 기술 (배울 레벨·점수는 종의 몇 번째 기술인지로 정함)
		Skill( Tpl tpl, float a, float b, int cd, Class<? extends Buff> buff, int icon ){
			this.minLevel = 0; this.cost = 0; this.tpl = tpl; this.a = a; this.b = b; this.cd = cd; this.buff = buff;
			this.icon = icon; this.tint = 0xFFB0FF; this.exclusive = false; this.unique = true;
		}
		//전용 기술
		Skill( int icon ){
			this.minLevel = 0; this.cost = 0; this.tpl = Tpl.SPECIAL; this.a = 0; this.b = 0; this.cd = 0; this.buff = null;
			this.icon = icon; this.tint = G_; this.exclusive = true; this.unique = false;
		}

		public String title(){
			return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase() );
		}

		//설명: 전용 기술은 따로 쓴 글, 나머지는 효과 틀 + 수치로 만듦
		public String desc(){
			if (exclusive) return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase() + "_desc" );
			String bn = buff == null ? "" : Messages.get( buff, "name" );
			int pa = Math.round( a * 100 );
			switch (tpl){
				case STAT_ACC: case STAT_EVA: case STAT_DR:
					return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase(), (int) a, (int) b );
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
				case HEAL_ALLY: case BARRIER: case KNOCK: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase(), pa, cd );
				case BLINK: case PULL: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase(), (int) a, cd );
				case REGEN: return Messages.get( TamerPartner.class, "tpl_regen", (int) a );
				case RANGED_BONUS: return Messages.get( TamerPartner.class, (int) b <= 1 ? "tpl_ranged_bonus_any" : "tpl_ranged_bonus", pa, (int) b );
				case BARRAGE: return Messages.get( TamerPartner.class, "tpl_barrage", cd, Math.round( (a - 1) * 100 ) );
				case TAUNT: return Messages.get( TamerPartner.class, "tpl_taunt", (int) a, cd );
				case BONUS_VS: return Messages.get( TamerPartner.class, "tpl_bonus_vs", pa, bn );
				default: return Messages.get( TamerPartner.class, "tpl_" + tpl.name().toLowerCase(), pa );
			}
		}

		public String shortDesc(){
			if (exclusive) return "";
			String bn = buff == null ? "" : Messages.get( buff, "name" );
			int pa = Math.round( a * 100 );
			switch (tpl){
				case ON_HIT: case PULSE_DEBUFF: case BONUS_VS:
					return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase(), tpl == Tpl.PULSE_DEBUFF ? (int) a : pa, bn );
				case HIT_EXTRA: return Messages.get( TamerPartner.class, "tplshort_hit_extra", pa, Math.round( b * 100 ) );
				case KNOCK: case BARRAGE: return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase(), cd );
				case REGEN: return Messages.get( TamerPartner.class, "tplshort_regen", (int) a );
				case STAT_ACC: case STAT_EVA: case STAT_DR: case PULSE_DAMAGE: case DASH: case HEAL_SELF: case HEAL_ALLY:
				case BARRIER: case BLINK: case PULL: case TAUNT:
					return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase() );
				default: return Messages.get( TamerPartner.class, "tplshort_" + tpl.name().toLowerCase(), pa );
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
			}
			return out;
		}
	}

	//고유 기술 배울 레벨·훈련 점수 (종의 첫째·둘째·셋째 기술)
	public static final int[] UNIQUE_LEVEL = { 5, 12, 20 }, UNIQUE_COST = { 2, 3, 4 };

	//몬스터 종: 유형과 고유 기술 3개
	public enum Species {
		RAT( Kind.MELEE, Skill.RAT_GNAW, Skill.RAT_SCURRY, Skill.RAT_TENACITY ),
		SNAKE( Kind.MELEE, Skill.SNAKE_VENOM, Skill.SNAKE_COIL, Skill.SNAKE_STRIKE ),
		GNOLL( Kind.MELEE, Skill.GNOLL_SPEAR, Skill.GNOLL_YELL, Skill.GNOLL_HIDE ),
		CRAB( Kind.MELEE, Skill.CRAB_REGROW, Skill.CRAB_PINCH, Skill.CRAB_SIDESTEP ),
		SLIME( Kind.SPECIAL, Skill.SLIME_GEL, Skill.SLIME_SPRAY, Skill.SLIME_REFORM ),
		SKELETON( Kind.MELEE, Skill.SKEL_RATTLE, Skill.SKEL_UNDYING, Skill.SKEL_CRUSH ),
		THIEF( Kind.SPECIAL, Skill.THIEF_NIMBLE, Skill.THIEF_FEINT, Skill.THIEF_STAB ),
		DM100( Kind.RANGED, Skill.DM100_POWER, Skill.DM100_SURGE, Skill.DM100_CIRCUIT ),
		GUARD( Kind.SPECIAL, Skill.GUARD_TAUNT, Skill.GUARD_STANCE, Skill.GUARD_PRESS ),
		BAT( Kind.MELEE, Skill.BAT_ECHO, Skill.BAT_WINGS, Skill.BAT_SONIC ),
		BRUTE( Kind.MELEE, Skill.BRUTE_MENACE, Skill.BRUTE_STOMP, Skill.BRUTE_MUSCLE ),
		SHAMAN( Kind.RANGED, Skill.SHAMAN_FOCUS, Skill.SHAMAN_CHANT, Skill.SHAMAN_VEIL ),
		SPINNER( Kind.SPECIAL, Skill.SPIN_SILK, Skill.SPIN_PREY, Skill.SPIN_AMBUSH ),
		DM200( Kind.SPECIAL, Skill.DM200_PLATE, Skill.DM200_REPAIR, Skill.DM200_RAM ),
		ELEMENTAL( Kind.SPECIAL, Skill.ELEM_BURST, Skill.ELEM_ARMOR, Skill.ELEM_SPARK ),
		MONK( Kind.MELEE, Skill.MONK_PRESSURE, Skill.MONK_IRON, Skill.MONK_MEDITATE ),
		WARLOCK( Kind.RANGED, Skill.WARLOCK_HEX, Skill.WARLOCK_SIPHON, Skill.WARLOCK_SHROUD ),
		GOLEM( Kind.SPECIAL, Skill.GOLEM_GUARD, Skill.GOLEM_STONE, Skill.GOLEM_SLAM ),
		SUCCUBUS( Kind.SPECIAL, Skill.SUCC_ADORE, Skill.SUCC_DANCE, Skill.SUCC_VEIL ),
		EYE( Kind.RANGED, Skill.EYE_PIERCE, Skill.EYE_DREAD, Skill.EYE_GAZE ),
		SCORPIO( Kind.RANGED, Skill.SCORP_STING, Skill.SCORP_CARAPACE, Skill.SCORP_SNIPE ),
		RIPPER( Kind.MELEE, Skill.RIP_HUNT, Skill.RIP_HIDE, Skill.RIP_FURY ),
		GNOLL_SCOUT( Kind.MELEE, Skill.SCOUT_STEP, Skill.SCOUT_AMBUSH, Skill.SCOUT_CHASE ),
		JAVELINEER( Kind.RANGED, Skill.JAV_PRACTICE, Skill.JAV_PIERCE, Skill.JAV_DISTANCE ),
		SCRAP_GNOLL( Kind.MELEE, Skill.SCRAP_SPIKES, Skill.SCRAP_SWING, Skill.SCRAP_HIDE ),
		CENTURION( Kind.MELEE, Skill.CENT_FORMATION, Skill.CENT_ORDER, Skill.CENT_WARCRY ),
		KNIGHT( Kind.MELEE, Skill.KNIGHT_VALOR, Skill.KNIGHT_CHARGE, Skill.KNIGHT_BLADE ),
		BRIDE( Kind.SPECIAL, Skill.BRIDE_GRACE, Skill.BRIDE_ADORE, Skill.BRIDE_VEIL ),
		STATUE( Kind.MELEE, Skill.STATUE_GUARD, Skill.STATUE_STONE, Skill.STATUE_SMITE ),
		MIMIC( Kind.MELEE, Skill.MIMIC_GULP, Skill.MIMIC_LID, Skill.MIMIC_SNAP ),
		WRAITH( Kind.SPECIAL, Skill.WRAITH_CHILL, Skill.WRAITH_WAIL, Skill.WRAITH_SIPHON ),
		PIRANHA( Kind.MELEE, Skill.PIR_BITE, Skill.PIR_FRENZY, Skill.PIR_SCALES ),
		CRYSTAL_GUARDIAN( Kind.MELEE, Skill.CG_SHARDS, Skill.CG_WARD, Skill.CG_MIRROR ),
		CRYSTAL_WISP( Kind.RANGED, Skill.CW_PRISM, Skill.CW_FLASH, Skill.CW_GLOW ),
		GNOLL_GUARD( Kind.MELEE, Skill.GG_BRACE, Skill.GG_THRUST, Skill.GG_SHOUT ),
		GNOLL_SAPPER( Kind.SPECIAL, Skill.SAP_TREMOR, Skill.SAP_TOUGH, Skill.SAP_PICK ),
		GENERIC_MELEE( Kind.MELEE, Skill.GEN_M_SMASH, Skill.GEN_M_GRIT, Skill.GEN_M_TOUGH ),
		GENERIC_RANGED( Kind.RANGED, Skill.GEN_R_AIM, Skill.GEN_R_HARASS, Skill.GEN_R_GUARD ),
		GENERIC_SPECIAL( Kind.SPECIAL, Skill.GEN_S_CONFUSE, Skill.GEN_S_MEND, Skill.GEN_S_DODGE );

		public final Kind kind;
		public final Skill[] uniques;
		Species( Kind kind, Skill... uniques ){
			this.kind = kind; this.uniques = uniques;
		}
	}

	//몬스터 → 종 (희귀 변종·수정 광맥 변종은 원래 몬스터를 물려받아 같은 종)
	public static Species speciesOf( Mob m ){
		if (m == null) return Species.GENERIC_MELEE;
		if (m instanceof Statue) return Species.STATUE;
		if (m instanceof Mimic) return Species.MIMIC;
		if (m instanceof Wraith) return Species.WRAITH;
		if (m instanceof Piranha) return Species.PIRANHA;
		if (m instanceof CrystalGuardian) return Species.CRYSTAL_GUARDIAN;
		if (m instanceof CrystalWisp) return Species.CRYSTAL_WISP;
		if (m instanceof GnollGuard) return Species.GNOLL_GUARD;
		if (m instanceof GnollSapper) return Species.GNOLL_SAPPER;
		if (m instanceof GnollTrickster) return Species.JAVELINEER;
		if (m instanceof Rat) return Species.RAT;
		if (m instanceof Snake) return Species.SNAKE;
		if (m instanceof GnollScout) return Species.GNOLL_SCOUT;
		if (m instanceof GnollJavelineer) return Species.JAVELINEER;
		if (m instanceof ScrapGnoll) return Species.SCRAP_GNOLL;
		if (m instanceof GnollCenturion) return Species.CENTURION;
		if (m instanceof Gnoll) return Species.GNOLL;
		if (m instanceof Crab) return Species.CRAB;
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
		Collections.addAll( out, speciesOf( m ).uniques );
		out.addAll( Skill.pool( kindOf( m ) ) );
		return out;
	}

	public static int learnLevel( Mob m, Skill s ){
		if (!s.unique) return s.minLevel;
		Skill[] u = speciesOf( m ).uniques;
		for (int i = 0; i < u.length; i++) if (u[i] == s) return UNIQUE_LEVEL[i];
		return 99;
	}

	public static int learnCost( Mob m, Skill s ){
		if (!s.unique) return s.cost;
		Skill[] u = speciesOf( m ).uniques;
		for (int i = 0; i < u.length; i++) if (u[i] == s) return UNIQUE_COST[i];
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
	private static final Class<?>[] UNTAMABLE = { Swarm.class, Bee.class, Necromancer.class, Ghoul.class, GhoulGnoll.class };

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

	public static class Bond extends Buff {

		{
			type = buffType.POSITIVE;
			revivePersists = true;
		}

		public int uid;
		public int level = 1, exp = 0, tp = 0;
		public int nativeLvl = 1, baseHT = 10;
		public ArrayList<Skill> skills = new ArrayList<>();
		public Skill exclusive = null;

		//기술별 재사용 대기 (턴)
		final HashMap<Skill, Integer> cds = new HashMap<>();
		int regen;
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
			return exclusive == s || skills.contains( s );
		}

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
		boolean ready( Skill s ){ return cooldown( s ) <= 0; }
		void use( Skill s ){ cds.put( s, s.cd ); }

		float capsuleBonus(){
			return TamingCapsule.powerBonus();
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
				case SPECIAL: return 1f + 0.008f * (level - 1);
				default: return 1f;
			}
		}

		public int computeHT(){
			float t = 1f + 0.1f * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.HARDY_PARTNERS );
			t += statSum( Tpl.STAT_HP );
			return Math.max( 4, Math.round( baseHT * hpCurve( level ) / hpCurve( nativeLvl ) * capsuleBonus() * t * kindHP() ) );
		}

		public float dmgMul(){
			float f = dmgCurve( level ) / dmgCurve( nativeLvl ) * capsuleBonus() * kindDmg() * (1f + gearDmgPct() / 100f);
			f *= 1f + 0.07f * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.FERAL_POWER );
			if (target != null && target.HP * 2 < target.HT) f *= 1f + sum( Tpl.LOW_HP_DMG, false );
			if (has( Skill.COMMAND )) f *= 1.15f;
			return f;
		}

		public int accBonus(){
			int b = Math.round( 1.3f * (level - nativeLvl) );
			if (kind() == Kind.RANGED) b += level / 4;
			b += Math.round( statSum( Tpl.STAT_ACC ) );
			b += gearAcc();
			b += 2 * talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.FERAL_POWER );
			return b;
		}

		public int evaBonus(){
			int b = Math.round( 1.1f * (level - nativeLvl) );
			if (kind() == Kind.SPECIAL) b += level / 4;
			b += Math.round( statSum( Tpl.STAT_EVA ) );
			b += gearEva();
			if (has( Skill.SHADOW_HAND )) b += 2 + level / 5;
			return b;
		}

		public int drBonus(){
			int b = Math.max( 0, Math.round( 0.5f * (level - nativeLvl) ) );
			if (kind() == Kind.MELEE) b += level / 5;
			b += Math.round( statSum( Tpl.STAT_DR ) );
			b += gearDR();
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
				if (talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.DRILL_MASTER ) >= 2 && level % 2 == 0) tp++;
			}
			if (level >= MAX_LEVEL) exp = 0;
			else if (level >= cap) exp = Math.min( exp, expToLevel( level ) );
			if (level > from) onLevelUp( from, before );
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
				if (talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.DRILL_MASTER ) >= 2 && level % 2 == 0) tp++;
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
			if (target instanceof Mob && target.isAlive() && target.HP > 0){
				Mob m = (Mob) target;
				//추방자의 결의·재생 기술
				int period = has( Skill.EXILE_WILL ) ? 2 : 0;
				for (Skill s : skills) if (s.tpl == Tpl.REGEN) period = period == 0 ? (int) s.a : Math.min( period, (int) s.a );
				if (period > 0 && target.HP < target.HT && ++regen >= period){
					regen = 0;
					target.HP = Math.min( target.HT, target.HP + 1 + target.HT / 50 );
				}
				Char enemy = m.enemy;
				boolean fighting = m.state == m.HUNTING && enemy != null && enemy.isAlive() && enemy.alignment == Char.Alignment.ENEMY;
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
				for (Skill s : skills.toArray( new Skill[0] )){
					if (!ready( s )) continue;
					if (activate( m, s, enemy, fighting )) use( s );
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
				default:
					break;
			}
			if (!fighting) return false;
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
							ch.damage( Math.round( (level / 2f + Random.NormalIntRange( 1, Math.max( 1, level ) )) * capsuleBonus() * s.b ), m );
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
					enemy.damage( Math.round( m.damageRoll() * dmgMul() * s.b ), m );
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
			if (Dungeon.level.distance( m.pos, enemy.pos ) > 6 || m.fieldOfView == null || !m.fieldOfView[enemy.pos]) return false;
			Ballistica path = new Ballistica( m.pos, enemy.pos, Ballistica.PROJECTILE );
			if (path.collisionPos != enemy.pos) return false;
			int dmg = Math.round( (level / 2f + Random.NormalIntRange( 1, Math.max( 1, level ) )) * capsuleBonus() * 1.3f );
			if (m.sprite != null && m.sprite.parent != null){
				com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.boltFromChar( m.sprite.parent,
						com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.FORCE, m.sprite, enemy.pos, null );
			}
			enemy.damage( dmg, m );
			if (enemy.sprite != null) enemy.sprite.flash();
			Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 0.7f, 1.3f );
			fx( m, "fx_skill", CharSprite.WARNING, Skill.CORRODE.title() );
			return true;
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
				SKILLS = "skills", EXCL = "exclusive", CD_KEYS = "cd_keys", CD_VALS = "cd_vals", REGEN = "regen", COUNTER = "counter";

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
		}
	}

	//적에게 나쁜 효과 걸기 (출혈·독은 동료 레벨에 따라 세짐)
	static void debuff( Char e, Class<? extends Buff> cls, float dur, Mob src ){
		if (cls == null || e == null || !e.isAlive()) return;
		Bond b = bond( src );
		int lvl = b == null ? 1 : b.level;
		if (cls == Bleeding.class) Buff.affect( e, Bleeding.class ).set( 2 + lvl / 3f );
		else if (cls == Poison.class) Buff.affect( e, Poison.class ).set( 3 + lvl / 3f );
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
				Messages.get( TamerPartner.class, "kind_" + kindOf( m ).name().toLowerCase() ) );
		ArrayList<String> names = new ArrayList<>();
		if (b.exclusive != null) names.add( "★" + b.exclusive.title() );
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

	//나와 있는 동료 모두 (무리 지휘관은 여럿을 함께 꺼냄)
	public static ArrayList<Mob> activePartners(){
		ArrayList<Mob> out = new ArrayList<>();
		if (Dungeon.level == null) return out;
		for (Mob m : Dungeon.level.mobs){
			if (m.buff( Bond.class ) != null && m.isAlive()) out.add( m );
		}
		return out;
	}

	//한 번에 꺼내 둘 수 있는 동료 수: 기본 1, 무리 지휘관 2 (+큰 무리 특성 한 점마다 1)
	public static int maxOut(){
		Hero h = Dungeon.hero;
		if (h == null || h.subClass != com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.PACKMASTER) return 1;
		return 2 + h.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.LARGER_PACK );
	}

	public static Mob activePartner(){
		if (Dungeon.level == null) return null;
		for (Mob m : Dungeon.level.mobs){
			if (m.buff( Bond.class ) != null && m.isAlive()) return m;
		}
		return null;
	}

	//새 동료 만들기 (잡을 때)
	// ───────────────────────── 석상의 장비 ─────────────────────────

	//움직이는 석상·갑옷 입은 석상이 들고 있던 무기·갑옷을 담아 둠 (쓰러뜨려 떨어뜨린 것과 별개로 동료가 그대로 지님)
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
				f *= 1.6f;
				b.counter = false;
			}
			if (adj){
				for (Skill s : b.skills) if (s.tpl == Tpl.KNOCK && b.ready( s )) f *= 1f + s.a;
			} else if (enemy != null){
				f *= rangedFactor( b, (Mob) attacker, enemy );   //전갈처럼 떨어져서 치는 공격
			}
			f *= packHunt( (Mob) attacker, enemy );
			if (enemy != null && enemy.buff( PackMark.class ) != null){
				f *= 1f + 0.15f * Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_TACTICS );
			}
			return f;
		}
		//놀 백부장 동료가 곁에 있으면 테이머도 힘이 남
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
		int pts = Bond.talent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_HUNT );
		if (pts <= 0 || enemy == null) return 1f;
		for (Mob o : activePartners()){
			if (o != partner && Dungeon.level.distance( o.pos, enemy.pos ) <= 2) return 1f + 0.1f * pts;
		}
		return 1f;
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
			}
		}
		return f;
	}

	//동료가 적을 맞혔을 때 걸리는 효과 (근접은 그대로, 원거리형은 원거리 공격에도). 늘어난 피해를 돌려줌
	static int onPartnerHit( Bond b, Mob partner, Char enemy, int dmg, boolean melee ){
		for (Skill s : b.skills){
			switch (s.tpl){
				case ON_HIT:
					if (Random.Float() < s.a) debuff( enemy, s.buff, s.b, partner );
					break;
				case HIT_EXTRA:
					if (Random.Float() < s.a){
						dmg += Math.round( dmg * s.b );
						if (enemy.sprite != null) enemy.sprite.flash();
					}
					break;
				case HIT_HEAL:
					heal( partner, Math.round( dmg * s.a ) );
					break;
				case BONUS_VS:
					if (s.buff != null && enemy.buff( s.buff ) != null) dmg += Math.round( dmg * s.a );
					break;
				case KNOCK:
					if (melee && b.ready( s )){
						b.use( s );
						if (enemy.isAlive() && !Char.hasProp( enemy, Char.Property.IMMOVABLE )){
							Ballistica knock = new Ballistica( enemy.pos, enemy.pos + (enemy.pos - partner.pos), Ballistica.MAGIC_BOLT );
							WandOfBlastWave.throwChar( enemy, knock, 1, false, true, partner );
						}
					}
					break;
				default: break;
			}
		}
		//피의 송곳니: 피 흘리는 적에게 더 세게, 피를 빨아 회복
		if (b.has( Skill.BLOOD_FANG ) && enemy.buff( Bleeding.class ) != null){
			dmg += Math.round( dmg * 0.35f );
			heal( partner, Math.round( dmg * 0.2f ) );
		}
		//산성 체액: 산성 점액이 묻은 적에게 더 세게
		if (b.has( Skill.ACID_BODY ) && enemy.buff( Ooze.class ) != null) dmg += Math.round( dmg * 0.35f );
		if (b.has( Skill.BLOOD_KISS ) && Dungeon.hero.isAlive()) heal( Dungeon.hero, Math.round( dmg * 0.1f ) );
		return dmg;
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
			}
		}
		return dmg;
	}

	private static void heal( Char ch, int amount ){
		if (amount <= 0 || !ch.isAlive()) return;
		ch.HP = Math.min( ch.HT, ch.HP + amount );
		if (ch.sprite != null) ch.sprite.showStatus( CharSprite.POSITIVE, Integer.toString( amount ) );
	}

	//동료가 행동하는 중(빔·폭발 등)에 영웅·다른 아군이 다치지 않게
	public static boolean blockFriendlyFire( Char target, Object src ){
		Actor cur = Actor.currentActor();
		if (!(cur instanceof Mob) || cur == target || ((Mob) cur).buff( Bond.class ) == null) return false;
		if (target.alignment != Char.Alignment.ALLY) return false;
		if (src instanceof Char && ((Char) src).alignment == Char.Alignment.ENEMY) return false;
		return true;
	}

	//동료의 원거리 기술·마법 피해도 레벨에 맞게 키움 (근접은 Char.attack 에서 이미 키움)
	public static int scaleIndirect( Char target, int dmg, Object src ){
		if (MELEE || target.alignment != Char.Alignment.ENEMY) return dmg;
		Actor cur = Actor.currentActor();
		Bond b = cur instanceof Mob ? ((Mob) cur).buff( Bond.class ) : null;
		if (b == null) return dmg;
		if (src instanceof Char && src != cur) return dmg;
		Mob p = (Mob) cur;
		int dist = Dungeon.level.distance( p.pos, target.pos );
		dmg = Math.round( dmg * b.dmgMul() * rangedFactor( b, p, target ) * packHunt( p, target )
				* com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ExplorerTools.edgeFactor( p ) );
		//원거리형 동료는 '맞혔을 때' 기술이 원거리 공격에도 걸림 (붙어서 칠 때는 Char.attack 에서)
		if (b.kind() == Kind.RANGED && dist >= 2) dmg = onPartnerHit( b, p, target, dmg, false );
		return dmg;
	}

	//동료가 쓰러지면 죽지 않고 캡슐로 돌아감
	public static boolean faint( Mob m, Object cause ){
		Bond b = m.buff( Bond.class );
		if (b == null) return false;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return false;
		m.HP = 0;
		if (m.sprite != null && Dungeon.level.heroFOV[m.pos]){
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		GLog.w( Messages.get( TamerPartner.class, "fainted", m.name() ) );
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
		if (SUPPRESS_REMNANT) return;
		if (cause == Chasm.class || Dungeon.hero == null || !Dungeon.hero.isAlive()) return;
		if (TamingCapsule.get() == null || !tamable( m )) return;
		if (m.getClass() == null || Reflection.newInstance( m.getClass() ) == null) return;
		Class<? extends ChampionEnemy> champ = null;
		for (ChampionEnemy c : m.buffs( ChampionEnemy.class )){ champ = c.getClass(); break; }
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
				if (sb != null && sb.level < MAX_LEVEL) sb.gainExp( Math.max( 1, Math.round( expFor( killed, sb.level ) * 0.25f * share ) ) );
			}
		}
	}

	//테이머의 도시락: 음식을 먹으면 나와 있는 동료(없으면 캡슐 안 동료 모두)가 체력을 되찾음
	public static void onFoodEaten( Hero hero ){
		int pts = hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.TAMERS_MEAL );
		if (pts <= 0) return;
		float pct = pts >= 2 ? 0.35f : 0.2f;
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
	public static class PackMark extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff {
		{ type = buffType.NEGATIVE; }
	}

	//곁을 지키는 유대: 테이머와 동료가 2칸 안에 있으면 둘 다 받는 피해가 줄어듦
	public static int guard( Char target, int dmg ){
		if (dmg <= 0 || Dungeon.hero == null) return dmg;
		Bond tb = bond( target );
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
		int pts = Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.BOND_GUARD );
		if (pts <= 0) return dmg;
		if (target != Dungeon.hero && bond( target ) == null) return dmg;
		for (Mob p : activePartners()){
			if ((target == Dungeon.hero || target == p) && Dungeon.level.distance( p.pos, Dungeon.hero.pos ) <= 2){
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
			if (cap != null) cap.restTick();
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
			y = owner.y - height() - 1f - (float) Math.abs( Math.sin( time * 2.5f ) );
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
