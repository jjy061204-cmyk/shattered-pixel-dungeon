/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머의 동료가 진화한 모습들 (12-27) — 던전에 저절로 나오지 않음 (경험치 0)
 *  - 하수구 몬스터는 두 갈래(원작 희귀 변종·상위 몬스터 / 여기의 모습), 감옥·광산(놀 제국·흡혈귀의 성·수정 광맥)은 한 갈래
 *  - 모두 원래 몬스터를 물려받아 종·고유 기술·고유기가 그대로 이어지고, 능력치가 오르며 전용 능력을 하나씩 타고남 (EvolvedTraits)
 *  - 진화 표는 TamerPartner.EVOLUTIONS, 그림은 sprites/EvolvedSprites (tools/art-src/tamer_evo)
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.EvolvedSprites;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class EvolvedMobs {

	// ───────────────────────── 하수구 ─────────────────────────

	public static class PlagueRat extends Rat {
		{
			spriteClass = EvolvedSprites.PlagueRat.class;
			HP = HT = 13;
			defenseSkill = 3;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 2, 5 ); }
		@Override public int attackSkill( Char target ){ return 10; }
	}

	public static class Cobra extends Snake {
		{
			spriteClass = EvolvedSprites.Cobra.class;
			HP = HT = 7;
			defenseSkill = 27;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 2, 6 ); }
		@Override public int attackSkill( Char target ){ return 13; }
	}

	public static class Python extends Snake {
		{
			spriteClass = EvolvedSprites.Python.class;
			HP = HT = 14;
			defenseSkill = 12;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 2, 5 ); }
		@Override public int attackSkill( Char target ){ return 12; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 2 ); }
	}

	//놀 궁수: 떨어진 적에게 활을 쏨 (종은 투척병과 같은 원거리형)
	public static class GnollArcher extends Gnoll {
		public static final int RANGE = 5;
		{
			spriteClass = EvolvedSprites.GnollArcher.class;
			HP = HT = 13;
			defenseSkill = 6;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 2, 6 ); }
		@Override public int attackSkill( Char target ){ return 14; }
		@Override
		protected boolean canAttack( Char enemy ){
			return super.canAttack( enemy ) || (Dungeon.level.distance( pos, enemy.pos ) <= RANGE
					&& new Ballistica( pos, enemy.pos, Ballistica.PROJECTILE ).collisionPos == enemy.pos);
		}
	}

	public static class FiddlerCrab extends Crab {
		{
			spriteClass = EvolvedSprites.FiddlerCrab.class;
			HP = HT = 18;
			defenseSkill = 5;
			baseSpeed = 1.5f;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 2, 9 ); }
		@Override public int attackSkill( Char target ){ return 14; }
	}

	public static class PredatorSlime extends Slime {
		{
			spriteClass = EvolvedSprites.PredatorSlime.class;
			HP = HT = 22;
			defenseSkill = 6;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 3, 6 ); }
		@Override public int attackSkill( Char target ){ return 14; }
	}

	// ───────────────────────── 감옥 ─────────────────────────

	public static class SkeletonWarrior extends Skeleton {
		{
			spriteClass = EvolvedSprites.SkeletonWarrior.class;
			HP = HT = 31;
			defenseSkill = 10;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 4, 12 ); }
		@Override public int attackSkill( Char target ){ return 14; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 3 ); }
	}

	public static class DM150 extends DM100 {
		{
			spriteClass = EvolvedSprites.DM150.class;
			HP = HT = 25;
			defenseSkill = 9;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 3, 10 ); }
		@Override protected int zapRoll(){ return Random.NormalIntRange( 4, 12 ); }
		@Override public int attackSkill( Char target ){ return 14; }
	}

	public static class GuardCaptain extends Guard {
		{
			spriteClass = EvolvedSprites.GuardCaptain.class;
			HP = HT = 50;
			defenseSkill = 11;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 5, 14 ); }
		@Override public int attackSkill( Char target ){ return 14; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 3 ); }
	}

	// ───────────────────────── 광산 ─────────────────────────

	public static class GreatBat extends Bat {
		{
			spriteClass = EvolvedSprites.GreatBat.class;
			HP = HT = 37;
			defenseSkill = 16;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 6, 20 ); }
		@Override public int attackSkill( Char target ){ return 18; }
		@Override
		public int attackProc( Char enemy, int damage ){
			int missing = HT - HP;
			damage = super.attackProc( enemy, damage );
			//넘치는 피: 흡혈하고 남은 피는 방어막이 됨
			if (!VampireCastle.isLit( pos )) EvolvedTraits.overflow( this, VampireCastle.enemyDrain( damage - 4 ) - missing );
			return damage;
		}
	}

	//저주 셋 중 하나를 아무거나 거는 주술사
	public static class HighShaman extends Shaman {
		{
			spriteClass = EvolvedSprites.HighShaman.class;
			HP = HT = 42;
			defenseSkill = 16;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 6, 12 ); }
		@Override protected int boltRoll(){ return Random.NormalIntRange( 8, 17 ); }
		@Override public int attackSkill( Char target ){ return 20; }
		@Override protected void debuff( Char enemy ){ EvolvedTraits.curse( enemy ); }
	}

	public static class SpiderQueen extends Spinner {
		{
			spriteClass = EvolvedSprites.SpiderQueen.class;
			HP = HT = 61;
			defenseSkill = 18;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 11, 22 ); }
		@Override public int attackSkill( Char target ){ return 24; }
	}

	//여왕거미가 처치한 적에게서 부화하는 새끼 (잠시 함께 싸움)
	public static class Spiderling extends Mob {
		{
			spriteClass = EvolvedSprites.Spiderling.class;
			HP = HT = 10;
			defenseSkill = 12;
			baseSpeed = 1.5f;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		public int min = 1, max = 4, acc = 12;
		@Override public int damageRoll(){ return Random.NormalIntRange( min, max ); }
		@Override public int attackSkill( Char target ){ return acc; }
		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			b.put( "min", min ); b.put( "max", max ); b.put( "acc", acc );
		}
		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			min = b.getInt( "min" ); max = b.getInt( "max" ); acc = b.getInt( "acc" );
		}
	}

	// ───────────────────────── 놀 제국 ─────────────────────────

	public static class GnollAssassin extends GnollScout {
		{
			spriteClass = EvolvedSprites.GnollAssassin.class;
			HP = HT = 36;
			defenseSkill = 20;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 7, 20 ); }
		@Override public int attackSkill( Char target ){ return 20; }
	}

	public static class JavelinCaptain extends GnollJavelineer {
		{
			spriteClass = EvolvedSprites.JavelinCaptain.class;
			HP = HT = 60;
			defenseSkill = 18;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int range(){ return super.range() + 1; }
		@Override public int damageRoll(){ return Random.NormalIntRange( 11, 20 ); }
		@Override public int attackSkill( Char target ){ return 24; }
	}

	public static class SteelGnoll extends ScrapGnoll {
		{
			spriteClass = EvolvedSprites.SteelGnoll.class;
			HP = HT = 97;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 12, 26 ); }
		@Override public int attackSkill( Char target ){ return 22; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 1, 3 ); }
	}

	public static class GnollLegate extends GnollCenturion {
		{
			spriteClass = EvolvedSprites.GnollLegate.class;
			HP = HT = 57;
			defenseSkill = 21;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 17, 23 ); }
		@Override public int attackSkill( Char target ){ return 26; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 3 ); }
	}

	// ───────────────────────── 흡혈귀의 성 ─────────────────────────

	public static class BloodBishop extends BloodPriest {
		{
			spriteClass = EvolvedSprites.BloodBishop.class;
			HP = HT = 42;
			defenseSkill = 16;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 6, 12 ); }
		@Override protected int boltRoll(){ return Random.NormalIntRange( 8, 16 ); }
		@Override public int attackSkill( Char target ){ return 20; }
	}

	public static class WidowSpider extends BloodSpider {
		{
			spriteClass = EvolvedSprites.WidowSpider.class;
			HP = HT = 60;
			defenseSkill = 18;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 11, 22 ); }
		@Override public int attackSkill( Char target ){ return 24; }
	}

	public static class RoyalGuard extends CastleKnight {
		{
			spriteClass = EvolvedSprites.RoyalGuard.class;
			HP = HT = 97;
			defenseSkill = 13;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 12, 27 ); }
		@Override public int attackSkill( Char target ){ return 22; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 3 ); }
		@Override
		public int defenseProc( Char attacker, int damage ){
			int d = super.defenseProc( attacker, damage );
			//방패 반격: 방패로 막아 낸 순간
			if (damage > 0 && d <= 0) EvolvedTraits.shieldCounter( this, attacker );
			return d;
		}
	}

	public static class VampireCountess extends VampireBride {
		{
			spriteClass = EvolvedSprites.VampireCountess.class;
			HP = HT = 56;
			defenseSkill = 21;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 17, 23 ); }
		@Override public int attackSkill( Char target ){ return 26; }
	}

	// ───────────────────────── 수정 광맥 ─────────────────────────

	public static class PrismBat extends CrystalVeinMobs.CrystalBat {
		{
			spriteClass = EvolvedSprites.PrismBat.class;
			HP = HT = 37;
			defenseSkill = 17;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 6, 19 ); }
		@Override public int attackSkill( Char target ){ return 18; }
	}

	public static class CrystalHighShaman extends Shaman {
		{
			spriteClass = EvolvedSprites.CrystalHighShaman.class;
			HP = HT = 42;
			defenseSkill = 16;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 6, 12 ); }
		@Override protected int boltRoll(){ return Random.NormalIntRange( 8, 16 ); }
		@Override public int attackSkill( Char target ){ return 20; }
		@Override protected void debuff( Char enemy ){ EvolvedTraits.curse( enemy ); }
	}

	public static class ThornSpider extends CrystalVeinMobs.CrystalSpinner {
		{
			spriteClass = EvolvedSprites.ThornSpider.class;
			HP = HT = 63;
			defenseSkill = 17;
			EXP = 0; maxLvl = -1; lootChance = 0;
		}
		@Override public int damageRoll(){ return Random.NormalIntRange( 11, 21 ); }
		@Override public int attackSkill( Char target ){ return 23; }
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( 0, 4 ); }
	}
}
