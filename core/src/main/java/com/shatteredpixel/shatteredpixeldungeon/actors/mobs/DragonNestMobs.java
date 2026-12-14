/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지옥 갈림길 '고룡의 둥지' 몹
 *
 * 자리(원작)            → 고룡의 둥지
 *  서큐버스(매혹·순간이동) → 용 숭배 무녀: 매혹의 노래, 순간이동한 자리에 불씨를 남김
 *  악마의 눈(원거리 광선)  → 와이번: 날아다니며 3칸 직선 불 숨결 (1턴 예고)
 *  전갈(원거리 방해)       → 용인 사냥꾼: 불화살, 불구 대신 짧은 화상
 *  리퍼 악마(소환체)       → 새끼 비룡: 알 둥지에서 깨어나 뛰어올라 덮침
 *  악마 소환진(소환기)     → 알 둥지: 소환진과 같은 체력·주기, 불에 닿으면 오히려 빨리 깨어남
 *  희귀(2.5%)             → 용골 망령: 뼈만 남은 용, 느리지만 단단함
 * 능력치는 같은 자리 원작 몹과 같게 (설계서 '몹 자리표' 규칙)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Dewdrop;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.Potion;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfStrength;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Routes;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.DragonNestSprites;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.List;

public class DragonNestMobs {

	//이 층이 고룡의 둥지 루트의 지옥(21~25층)인지
	public static boolean active(){
		return Dungeon.branch == 0 && Dungeon.depth >= 21 && Dungeon.depth <= 25
				&& Routes.halls() == Routes.Halls.DRAGON_RUINS;
	}

	//예고 칸 색 (불 숨결): 금빛 주황
	public static final int WARN_COLOR = 0xFFAA22;

	// ───── 용 숭배 무녀 (서큐버스 자리) ─────
	public static class DragonPriestess extends Succubus {
		{
			spriteClass = DragonNestSprites.Priestess.class;
		}

		@Override
		protected boolean getCloser( int target ) {
			int from = pos;
			boolean moved = super.getCloser( target );
			//짧게 순간이동하면 떠난 자리에 불씨가 남음
			if (moved && from != pos && Dungeon.level.distance( from, pos ) > 1
					&& !Dungeon.level.water[from] && Dungeon.level.passable[from]){
				GameScene.add( Blob.seed( from, 3, Fire.class ) );
				if (Dungeon.level.heroFOV[from]) CellEmitter.center( from ).burst( FlameParticle.FACTORY, 6 );
			}
			return moved;
		}
	}

	// ───── 와이번 (악마의 눈 자리) ─────
	//가까이(3칸 안 직선)에 적이 있으면 1턴 동안 숨을 들이마시며 불 숨결이 지나갈 3칸을 표시하고, 다음 턴 그 칸들에 불을 뿜음.
	//표시된 칸을 벗어나면 피할 수 있음. 그 밖엔 물어뜯기
	public static class Wyvern extends Mob {

		public static final int RANGE = 3;

		{
			spriteClass = DragonNestSprites.WyvernSprite.class;

			HP = HT = 100;
			defenseSkill = 20;
			viewDistance = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light.DISTANCE;

			EXP = 13;
			maxLvl = 26;

			flying = true;

			loot = new Dewdrop();
			lootChance = 1f;
		}

		@Override
		public int damageRoll() {
			return Random.NormalIntRange( 20, 30 );
		}

		@Override
		public int attackSkill( Char target ) {
			return 30;
		}

		@Override
		public int drRoll() {
			return super.drRoll() + Random.NormalIntRange( 0, 10 );
		}

		private int[] breath = null;      //숨을 들이마신 상태면 불이 지나갈 칸들
		private int breathCooldown = 0;

		private List<Integer> breathPath( int target ){
			Ballistica b = new Ballistica( pos, target, Ballistica.STOP_SOLID );
			return b.subPath( 1, Math.min( RANGE, b.dist ) );
		}

		@Override
		protected boolean canAttack( Char enemy ) {
			if (breath != null) return true;
			if (breathCooldown <= 0 && enemy != null && enemy.invisible == 0 && !isCharmedBy( enemy ) && fieldOfView[enemy.pos]){
				if (breathPath( enemy.pos ).contains( enemy.pos )) return true;
			}
			return super.canAttack( enemy );
		}

		@Override
		protected boolean act() {
			if (breath != null && state != HUNTING){
				breath = null;
			}
			if (breathCooldown > 0) breathCooldown--;
			return super.act();
		}

		@Override
		protected boolean doAttack( Char enemy ) {
			if (breath != null){
				//표시한 칸에 불을 뿜음
				spend( attackDelay() );
				sprite.idle();
				exhale();
				return true;
			}
			if (breathCooldown <= 0 && breathPath( enemy.pos ).contains( enemy.pos )){
				//숨을 들이마시고 칸을 표시
				List<Integer> path = breathPath( enemy.pos );
				breath = new int[path.size()];
				for (int i = 0; i < path.size(); i++){
					breath[i] = path.get( i );
					if (Dungeon.level.heroFOV[breath[i]] || Dungeon.level.heroFOV[pos]){
						GameScene.targetedCell( breath[i], WARN_COLOR, 1f );
					}
				}
				sprite.turnTo( pos, enemy.pos );
				if (sprite instanceof DragonNestSprites.WyvernSprite) ((DragonNestSprites.WyvernSprite) sprite).inhale();
				if (Dungeon.level.heroFOV[pos]){
					Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 0.8f );
					GLog.w( Messages.get( Wyvern.class, "inhale" ) );
				}
				spend( attackDelay() );
				return true;
			}
			return super.doAttack( enemy );
		}

		public static class Breath {}

		private void exhale(){
			if (breath == null) return;
			Invisibility.dispel( this );
			boolean seen = false;
			for (int c : breath){
				if (c < 0 || c >= Dungeon.level.length()) continue;
				if (Dungeon.level.heroFOV[c]){
					CellEmitter.center( c ).burst( FlameParticle.FACTORY, 8 );
					seen = true;
				}
				if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, Fire.class ) );
				Char ch = Actor.findChar( c );
				if (ch == null || ch == this) continue;
				int dmg = Random.NormalIntRange( 25, 40 );
				ch.damage( dmg, new Breath() );
				if (ch.isAlive()){
					Buff.affect( ch, Burning.class ).reignite( ch, 4f );
				} else if (ch == Dungeon.hero){
					Dungeon.fail( this );
					GLog.n( Messages.get( Wyvern.class, "breath_kill" ) );
				}
			}
			if (seen) Sample.INSTANCE.play( Assets.Sounds.BURNING );
			breath = null;
			breathCooldown = Random.IntRange( 4, 6 );
		}

		@Override
		public void die( Object cause ) {
			flying = false;
			breath = null;
			super.die( cause );
		}

		private static final String BREATH = "breath";
		private static final String BREATH_CD = "breath_cd";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			if (breath != null) bundle.put( BREATH, breath );
			bundle.put( BREATH_CD, breathCooldown );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			breath = bundle.contains( BREATH ) ? bundle.getIntArray( BREATH ) : null;
			breathCooldown = bundle.getInt( BREATH_CD );
		}
	}

	// ───── 용인 사냥꾼 (전갈 자리) ─────
	//전갈처럼 멀리서 쏘고 붙으면 물러남. 불화살에 맞으면 불구 대신 짧은 화상
	public static class DragonkinHunter extends Mob {
		{
			spriteClass = DragonNestSprites.Hunter.class;

			HP = HT = 110;
			defenseSkill = 24;
			viewDistance = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light.DISTANCE;

			EXP = 14;
			maxLvl = 27;

			loot = Generator.Category.POTION;
			lootChance = 0.5f;
		}

		@Override
		public int damageRoll() {
			return Random.NormalIntRange( 30, 40 );
		}

		@Override
		public int attackSkill( Char target ) {
			return 36;
		}

		@Override
		public int drRoll() {
			return super.drRoll() + Random.NormalIntRange( 0, 16 );
		}

		@Override
		protected boolean canAttack( Char enemy ) {
			return !Dungeon.level.adjacent( pos, enemy.pos )
					&& (super.canAttack( enemy ) || new Ballistica( pos, enemy.pos, Ballistica.PROJECTILE ).collisionPos == enemy.pos);
		}

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			if (Random.Int( 2 ) == 0 && enemy.isAlive()){
				Buff.affect( enemy, Burning.class ).reignite( enemy, 3f );
			}
			return damage;
		}

		@Override
		protected boolean getCloser( int target ) {
			if (state == HUNTING) {
				return enemySeen && getFurther( target );
			} else {
				return super.getCloser( target );
			}
		}

		@Override
		public void aggro( Char ch ) {
			if (ch == null || fieldOfView == null
					|| fieldOfView.length != Dungeon.level.length() || fieldOfView[ch.pos]) {
				super.aggro( ch );
			}
		}

		@Override
		@SuppressWarnings("unchecked")
		public Item createLoot() {
			Class<? extends Potion> l;
			do {
				l = (Class<? extends Potion>) Random.oneOf( Generator.Category.POTION.classes );
			} while (l == PotionOfHealing.class || l == PotionOfStrength.class);
			return Reflection.newInstance( l );
		}
	}

	// ───── 새끼 비룡 (리퍼 악마 자리, 알 둥지에서 깨어남) ─────
	public static class Whelp extends RipperDemon {
		{
			spriteClass = DragonNestSprites.WhelpSprite.class;
			properties.remove( Property.DEMONIC );
			properties.remove( Property.UNDEAD );
		}
	}

	// ───── 알 둥지 (악마 소환진 자리) ─────
	public static class EggNest extends DemonSpawner {
		{
			spriteClass = DragonNestSprites.EggNestSprite.class;
			properties.remove( Property.DEMONIC );
		}

		@Override
		protected Mob newSpawn() {
			return new Whelp();
		}

		@Override
		protected boolean act() {
			//불에 닿으면 알이 따뜻해져 오히려 빨리 깨어남
			if (buff( Burning.class ) != null) spawnCooldown -= 3;
			return super.act();
		}
	}

	// ───── 용골 망령 (희귀, 2.5%) ─────
	//뼈만 남은 용. 걸음은 느리지만(2턴에 한 칸) 단단하고, 물리 피해를 덜 받음
	public static class BoneDragon extends Mob {
		{
			spriteClass = DragonNestSprites.BoneDragonSprite.class;

			HP = HT = 160;
			defenseSkill = 16;
			viewDistance = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light.DISTANCE;

			EXP = 20;
			maxLvl = 28;

			baseSpeed = 0.5f;

			loot = Generator.Category.WEAPON;
			lootChance = 0.25f;

			properties.add( Property.UNDEAD );
			properties.add( Property.INORGANIC );
		}

		@Override
		public int damageRoll() {
			return Random.NormalIntRange( 26, 42 );
		}

		@Override
		public int attackSkill( Char target ) {
			return 38;
		}

		@Override
		public int drRoll() {
			return super.drRoll() + Random.NormalIntRange( 8, 20 );
		}
	}

	//2.5% 확률로 일반 몹 하나를 대신함
	public static void addRare( ArrayList<Class<? extends Mob>> rotation ){
		if (!rotation.isEmpty() && Random.Float() < 0.025f){
			rotation.set( Random.Int( rotation.size() ), BoneDragon.class );
		}
	}

	//층별 자리표 (원작 지옥과 같은 비율)
	public static ArrayList<Class<? extends Mob>> rotation( int depth ){
		ArrayList<Class<? extends Mob>> r = new ArrayList<>();
		switch (depth){
			case 21: default:
				r.add( DragonPriestess.class ); r.add( DragonPriestess.class ); r.add( Wyvern.class );
				break;
			case 22:
				r.add( DragonPriestess.class ); r.add( Wyvern.class );
				break;
			case 23:
				r.add( DragonPriestess.class ); r.add( Wyvern.class ); r.add( Wyvern.class ); r.add( DragonkinHunter.class );
				break;
			case 24: case 25:
				r.add( DragonPriestess.class ); r.add( Wyvern.class ); r.add( Wyvern.class );
				r.add( DragonkinHunter.class ); r.add( DragonkinHunter.class ); r.add( DragonkinHunter.class );
				break;
		}
		return r;
	}

	//고룡의 둥지에서 원작 지옥 몹 대신 쓰는 몹 (함정·소환 등으로 원작 몹을 부를 때)
	public static Class<? extends Mob> swap( Class<? extends Mob> cls ){
		if (cls == Succubus.class) return DragonPriestess.class;
		if (cls == Eye.class) return Wyvern.class;
		if (cls == Scorpio.class) return DragonkinHunter.class;
		return cls;
	}
}
