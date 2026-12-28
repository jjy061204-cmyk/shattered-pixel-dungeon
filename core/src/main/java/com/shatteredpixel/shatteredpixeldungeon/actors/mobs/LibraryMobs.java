/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지옥 갈림길 '거대한 도서관' 몹 (12-29)
 *  서큐버스   → 잠식된 사서: 짧게 순간이동해 다가오고, 매혹 대신 잉크를 뿌려 시야와 힘을 빼앗음
 *  악마의 눈  → 살아 있는 마도서: 책장을 펼쳐 룬을 모은 뒤 광선을 쏨 (죽음의 시선과 같은 규칙)
 *  전갈       → 해골 필경사: 멀리서 깃펜을 던짐
 *  리퍼 악마  → 책벌레, 악마 소환진 → 좀먹은 서가
 *  희귀(2.5%) → 거니는 서가: 느리지만 단단하고, 맞으면 밀려남
 * 능력치는 같은 자리 원작 몹과 같게. 원시 정령 셋은 25층 도서관장이 불러냄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.Routes;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.LibrarySprites;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class LibraryMobs {

	public static boolean active(){
		return Dungeon.branch == 0 && Dungeon.depth >= 21 && Dungeon.depth <= 25
				&& Routes.halls() == Routes.Halls.GREAT_LIBRARY;
	}

	// ───── 잠식된 사서 (서큐버스 자리) ─────
	public static class Librarian extends Succubus {
		{
			spriteClass = LibrarySprites.Librarian.class;
			properties.remove( Property.DEMONIC );
		}

		@Override
		protected boolean charms() { return false; }

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			if (Random.Int( 3 ) == 0 && enemy.isAlive()){
				Buff.prolong( enemy, Blindness.class, 3f );
				Buff.prolong( enemy, Weakness.class, 6f );
				if (enemy.sprite != null && enemy.sprite.visible){
					enemy.sprite.burst( 0xFF1E2A54, 8 );
					Sample.INSTANCE.play( Assets.Sounds.WATER, 0.8f, 0.7f );
				}
			}
			return damage;
		}
	}

	// ───── 살아 있는 마도서 (악마의 눈 자리) ─────
	public static class Grimoire extends Eye {
		{
			spriteClass = LibrarySprites.Grimoire.class;
			properties.remove( Property.DEMONIC );
			properties.add( Property.INORGANIC );
		}
	}

	// ───── 해골 필경사 (전갈 자리) ─────
	public static class Scribe extends Scorpio {
		{
			spriteClass = LibrarySprites.Scribe.class;
			properties.remove( Property.DEMONIC );
			properties.add( Property.UNDEAD );
		}
	}

	// ───── 책벌레 (리퍼 악마 자리) ─────
	public static class Bookworm extends RipperDemon {
		{
			spriteClass = LibrarySprites.Bookworm.class;
			properties.remove( Property.DEMONIC );
			properties.remove( Property.UNDEAD );
		}
	}

	// ───── 좀먹은 서가 (악마 소환진 자리) ─────
	public static class WormNest extends DemonSpawner {
		{
			spriteClass = LibrarySprites.WormNest.class;
			properties.remove( Property.DEMONIC );
		}

		@Override
		protected Mob newSpawn() {
			return new Bookworm();
		}
	}

	// ───── 거니는 서가 (희귀, 2.5%) ─────
	public static class WalkingShelf extends Mob {
		{
			spriteClass = LibrarySprites.WalkingShelf.class;

			HP = HT = 180;
			defenseSkill = 10;
			viewDistance = Light.DISTANCE;

			EXP = 22;
			maxLvl = 28;

			baseSpeed = 0.5f;

			loot = Generator.Category.SCROLL;
			lootChance = 1f;

			properties.add( Property.INORGANIC );
		}

		@Override
		public int damageRoll() { return Random.NormalIntRange( 26, 42 ); }

		@Override
		public int attackSkill( Char target ) { return 38; }

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 8, 20 ); }

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			//맞은 적은 두 칸 밀려남
			if (enemy.isAlive() && !enemy.properties().contains( Property.IMMOVABLE )){
				Ballistica path = new Ballistica( pos, enemy.pos, Ballistica.STOP_TARGET );
				path = new Ballistica( path.collisionPos, path.path.get( path.path.size() - 1 ), Ballistica.PROJECTILE );
				WandOfBlastWave.throwChar( enemy, path, 2, false, false, this );
			}
			return damage;
		}
	}

	// ───── 원시 정령 (도서관장이 불러냄) ─────
	//붙으면 때리고, 떨어져 있으면 가끔 예고한 뒤 저마다의 힘을 씀 (예고 칸은 ChampionStrike — 피할 칸이 언제나 하나 남음)
	public static abstract class Primal extends Mob {

		{
			HP = HT = 90;
			defenseSkill = 18;
			viewDistance = Light.DISTANCE;

			EXP = 0;
			maxLvl = -2;

			flying = true;
			state = HUNTING;

			properties.add( Property.INORGANIC );
			properties.add( Property.BOSS_MINION );

			immunities.add( AllyBuff.class );
		}

		private int rest = 2;

		protected abstract boolean unleash( Char foe );

		@Override
		public int damageRoll() { return Random.NormalIntRange( 18, 26 ); }

		@Override
		public int attackSkill( Char target ) { return 32; }

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 10 ); }

		@Override
		protected boolean act() {
			if (paralysed <= 0 && ChampionStrike.pending( this )){
				spend( TICK );
				return true;
			}
			if (rest > 0) rest--;
			if (rest <= 0 && paralysed <= 0 && !keeperAims() && state == HUNTING && enemy != null && enemy.isAlive() && enemy.invisible <= 0
					&& fieldOfView != null && enemy.pos < fieldOfView.length && fieldOfView[enemy.pos]
					&& !Dungeon.level.adjacent( pos, enemy.pos ) && Dungeon.level.distance( pos, enemy.pos ) <= 7 && !isCharmedBy( enemy )){
				Char foe = enemy;
				if (unleash( foe )){
					rest = Random.IntRange( 5, 7 );
					if (sprite != null) sprite.turnTo( pos, foe.pos );
					spend( ChampionStrike.delay( this ) );
					return true;
				}
			}
			return super.act();
		}

		//도서관장이 겨누는 동안에는 겨누지 않음 (피할 길이 겹쳐 막히지 않게)
		private boolean keeperAims(){
			for (Mob m : Dungeon.level.mobs) if (m instanceof HeadLibrarian && ChampionStrike.pending( m )) return true;
			return false;
		}

		//주인이 쓰러지면 함께 흩어짐
		public void scatter(){
			if (sprite != null && Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( Speck.factory( Speck.WOOL ), 6 );
			HP = 0;
			die( null );
		}

		@Override
		public void die( Object cause ) {
			flying = false;
			super.die( cause );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "rest", rest );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			rest = bundle.getInt( "rest" );
		}
	}

	//바람: 곧게 내지르는 돌풍, 맞으면 밀려남
	public static class Gale extends Primal {
		{
			spriteClass = LibrarySprites.Gale.class;
			HP = HT = 80;
			defenseSkill = 26;
			baseSpeed = 1.5f;
		}

		@Override
		protected boolean unleash( Char foe ) {
			Ballistica b = new Ballistica( pos, foe.pos, Ballistica.STOP_SOLID );
			ArrayList<Integer> line = new ArrayList<>( b.subPath( 1, Math.min( 8, b.dist ) ) );
			if (!line.contains( foe.pos )) return false;
			ChampionStrike.aim( this, ChampionStrike.Style.WIND, line, 14, 22, 0 ).push( pos, 2 );
			return true;
		}
	}

	//바위: 발밑에서 돌기둥이 솟음, 맞으면 불구
	public static class Boulder extends Primal {
		{
			spriteClass = LibrarySprites.Boulder.class;
			HP = HT = 130;
			defenseSkill = 10;
			flying = false;
		}

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 4, 10 ); }

		@Override
		protected boolean unleash( Char foe ) {
			ArrayList<Integer> cells = new ArrayList<>();
			for (int n : PathFinder.NEIGHBOURS9) if (!Dungeon.level.solid[foe.pos + n]) cells.add( foe.pos + n );
			ChampionStrike.aim( this, ChampionStrike.Style.EARTH, cells, 16, 24, 0 );
			return true;
		}
	}

	//번개: 적이 선 자리에서 가로세로로 뻗는 벼락, 맞으면 취약
	public static class Bolt extends Primal {
		{
			spriteClass = LibrarySprites.Bolt.class;
		}

		@Override
		protected boolean unleash( Char foe ) {
			ArrayList<Integer> cells = new ArrayList<>();
			cells.add( foe.pos );
			for (int n : PathFinder.NEIGHBOURS4) for (int i = 1, c = foe.pos + n; i <= 3 && Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c]; i++, c += n) cells.add( c );
			ChampionStrike.aim( this, ChampionStrike.Style.STORM, cells, 14, 22, 0 );
			return true;
		}
	}

	// ───── 자리표 ─────

	public static void addRare( ArrayList<Class<? extends Mob>> rotation ){
		if (!rotation.isEmpty() && Random.Float() < 0.025f) rotation.set( Random.Int( rotation.size() ), WalkingShelf.class );
	}

	//층별 자리표 (원작 지옥과 같은 비율)
	public static ArrayList<Class<? extends Mob>> rotation( int depth ){
		ArrayList<Class<? extends Mob>> r = new ArrayList<>();
		switch (depth){
			case 21: default:
				r.add( Librarian.class ); r.add( Librarian.class ); r.add( Grimoire.class );
				break;
			case 22:
				r.add( Librarian.class ); r.add( Grimoire.class );
				break;
			case 23:
				r.add( Librarian.class ); r.add( Grimoire.class ); r.add( Grimoire.class ); r.add( Scribe.class );
				break;
			case 24: case 25:
				r.add( Librarian.class ); r.add( Grimoire.class ); r.add( Grimoire.class );
				r.add( Scribe.class ); r.add( Scribe.class ); r.add( Scribe.class );
				break;
		}
		return r;
	}
}
