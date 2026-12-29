/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가의 유물이 불러내는 허상 (12-26): 그림자 망토의 '남겨 둔 그림자'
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.CityLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MobSprite;
import com.watabou.utils.BArray;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;


public class RelicPhantoms {

	//움직이지 않고 적의 눈만 끄는 것. 시간이 지나면 사라짐
	private abstract static class Lure extends Mob {

		{
			alignment = Alignment.ALLY;
			state = PASSIVE;
			EXP = 0;
			maxLvl = -1;
			defenseSkill = 0;
			viewDistance = 1;
			properties.add( Property.INORGANIC );
			properties.add( Property.IMMOVABLE );
		}

		protected int left = 1;

		@Override
		protected boolean act(){
			if (--left <= 0){
				fade();
				return true;
			}
			enemy = null;
			state = PASSIVE;
			spend( TICK );
			return true;
		}

		protected void fade(){
			HP = 0;
			destroy();
			if (sprite != null) sprite.die();
		}

		@Override
		public void die( Object cause ){
			fade();
		}

		//버프는 걸리지 않음 (불타거나 얼지 않음)
		@Override
		public boolean add( Buff buff ){
			return false;
		}

		@Override
		public void beckon( int cell ){}

		@Override
		public int attackSkill( Char target ){ return 0; }

		@Override
		public int damageRoll(){ return 0; }

		private static final String LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			left = bundle.getInt( LEFT );
			state = PASSIVE;
		}
	}

	// ───────────────────────── 그림자 망토: 남겨 둔 그림자 ─────────────────────────

	public static class LeftShadow extends Lure {

		public static final int TURNS = 15;

		{
			spriteClass = LeftShadowSprite.class;
			HP = HT = 1;
		}

		//그 칸에 그림자를 일으킴. 한 번에 하나만
		public static void rise( Hero hero, int cell ){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof LeftShadow) ((LeftShadow) m).fade();
			LeftShadow s = new LeftShadow();
			s.left = Math.round( TURNS * com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.grace( hero, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows.class ) );
			s.pos = cell;
			GameScene.add( s );
			if (Dungeon.level.heroFOV[cell]){
				CellEmitter.get( cell ).burst( SmokeParticle.FACTORY, 6 );
				Sample.INSTANCE.play( Assets.Sounds.PUFF, 0.7f, 0.8f );
			}
			//영웅을 쫓던 적은 그림자를 영웅으로 봄
			for (Mob m : Dungeon.level.mobs){
				if (m.alignment == Alignment.ENEMY && m.isAlive() && m.state == m.HUNTING
						&& m.fieldOfView != null && m.fieldOfView.length == Dungeon.level.length() && m.fieldOfView[cell]) m.aggro( s );
			}
		}

		//눈에 보이기만 하면 멀리서도 자리를 바꿀 수 있음
		@Override
		public boolean canInteract( Char c ){
			return c == Dungeon.hero && (Dungeon.level.heroFOV[pos] || super.canInteract( c ));
		}

		@Override
		public boolean interact( Char c ){
			if (c != Dungeon.hero) return super.interact( c );
			Hero hero = Dungeon.hero;
			if (hero.rooted || (!Dungeon.level.passable[pos] && !hero.flying)) return true;
			PathFinder.buildDistanceMap( hero.pos, BArray.or( Dungeon.level.passable, Dungeon.level.avoid, null ) );
			if (PathFinder.distance[pos] == Integer.MAX_VALUE){
				GLog.w( Messages.get( this, "cant_reach" ) );
				return true;
			}
			int mine = pos;
			step( this, hero.pos );
			step( hero, mine );
			Dungeon.level.occupyCell( hero );
			Dungeon.observe();
			GameScene.updateFog();
			hero.spend( TICK );
			return true;
		}

		private static void step( Char ch, int cell ){
			ch.sprite.interruptMotion();
			if (Dungeon.level.heroFOV[cell] || Dungeon.level.heroFOV[ch.pos]) Sample.INSTANCE.play( Assets.Sounds.PUFF );
			ch.pos = cell;
			ch.sprite.place( cell );
			ch.sprite.emitter().burst( SmokeParticle.FACTORY, 8 );
		}
	}

	public static class LeftShadowSprite extends MobSprite {

		private Emitter smoke;

		public LeftShadowSprite(){
			super();
			texture( HeroClass.COLLECTOR.spritesheet() );
			int tier = Dungeon.hero == null ? 1 : Dungeon.hero.tier();
			TextureFilm film = new TextureFilm( texture, 12, 15 );
			int r = tier * (texture.width / 12);
			idle = new Animation( 1, true );
			idle.frames( film, r, r, r, r + 1, r, r, r + 1, r + 1 );
			run = idle.clone();
			attack = idle.clone();
			die = new Animation( 20, false );
			die.frames( film, r );
			play( idle );
			resetColor();
		}

		@Override
		public void resetColor(){
			super.resetColor();
			alpha( 0.8f );
			brightness( 0f );
		}

		@Override
		public void link( Char ch ){
			super.link( ch );
			renderShadow = false;
			if (smoke == null){
				smoke = emitter();
				smoke.pour( CityLevel.Smoke.factory, 0.2f );
			}
		}

		@Override
		public void update(){
			super.update();
			if (smoke != null) smoke.visible = visible;
		}

		@Override
		public void die(){
			if (visible) emitter().burst( SmokeParticle.FACTORY, 8 );
			super.die();
		}

		@Override
		public void kill(){
			super.kill();
			if (smoke != null) smoke.on = false;
		}

		@Override
		public int blood(){ return 0xFF000000; }
	}

	// ───────────────────────── 메마른 장미의 폭주: 돌아온 모험가들 (12-30) ─────────────────────────

	//장미에 깃들어 있던 옛 모험가. 폭주하는 동안 셋까지 함께 싸우고, 쓰러져도 잠시 뒤 다시 돌아옴
	public static class Remembered extends com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.DirectableAlly {

		{
			spriteClass = RememberedSprite.class;
			flying = false;
			EXP = 0;
			maxLvl = -1;
			state = HUNTING;
			properties.add( Property.UNDEAD );
			properties.add( Property.INORGANIC );
			immunities.add( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff.class );
		}

		private int left = 1, look = 0;

		public static int health( int p ){ return 20 + 4 * p; }
		public static int dmgMin( int p ){ return 2 + p / 3; }
		public static int dmgMax( int p ){ return 6 + p; }

		public static int standing(){
			int n = 0;
			for (Mob m : Dungeon.level.mobs) if (m instanceof Remembered && m.isAlive()) n++;
			return n;
		}

		public static void rise( Hero hero, int turns ){
			java.util.ArrayList<Integer> cells = new java.util.ArrayList<>();
			for (int i : PathFinder.NEIGHBOURS8){
				int c = hero.pos + i;
				if (Dungeon.level.passable[c] && findChar( c ) == null) cells.add( c );
			}
			if (cells.isEmpty()) return;
			boolean[] taken = new boolean[3];
			for (Mob m : Dungeon.level.mobs) if (m instanceof Remembered) taken[((Remembered) m).look] = true;
			Remembered r = new Remembered();
			while (r.look < 2 && taken[r.look]) r.look++;
			r.left = Math.max( 1, turns );
			r.HT = r.HP = health( hero.lvl );
			r.defenseSkill = 4 + hero.lvl;
			r.pos = com.watabou.utils.Random.element( cells );
			GameScene.add( r, 1f );
			Dungeon.level.occupyCell( r );
			CellEmitter.get( r.pos ).start( com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShaftParticle.FACTORY, 0.3f, 4 );
			Sample.INSTANCE.play( Assets.Sounds.GHOST, 0.7f, 1f );
		}

		public void leave(){
			if (!isAlive()) return;
			HP = 0;
			destroy();
			if (sprite != null) sprite.die();
		}

		@Override
		protected boolean act(){
			if (--left < 0){
				leave();
				return true;
			}
			return super.act();
		}

		@Override
		public int attackSkill( Char target ){ return 9 + Dungeon.hero.lvl; }

		@Override
		public int damageRoll(){ return com.watabou.utils.Random.NormalIntRange( dmgMin( Dungeon.hero.lvl ), dmgMax( Dungeon.hero.lvl ) ); }

		@Override
		public int drRoll(){ return super.drRoll() + com.watabou.utils.Random.NormalIntRange( 0, Dungeon.hero.lvl / 3 ); }

		private static final String LEFT = "left", LOOK = "look";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( LOOK, look );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			left = bundle.getInt( LEFT );
			look = bundle.getInt( LOOK );
		}
	}

	//원작 영웅들의 도트를 유령빛으로
	public static class RememberedSprite extends MobSprite {

		private static final HeroClass[] WHO = { HeroClass.WARRIOR, HeroClass.ROGUE, HeroClass.HUNTRESS };
		private int look = -1;

		public RememberedSprite(){
			super();
			dress( 0 );
		}

		private void dress( int who ){
			if (look == who) return;
			look = who;
			texture( WHO[who] == HeroClass.WARRIOR ? Assets.Sprites.WARRIOR : WHO[who] == HeroClass.ROGUE ? Assets.Sprites.ROGUE : Assets.Sprites.HUNTRESS );
			TextureFilm film = new TextureFilm( texture, 12, 15 );
			int r = 3 * (texture.width / 12);
			idle = new Animation( 1, true );
			idle.frames( film, r, r, r, r + 1, r, r, r + 1, r + 1 );
			run = new Animation( 20, true );
			run.frames( film, r + 2, r + 3, r + 4, r + 5, r + 6, r + 7 );
			attack = new Animation( 15, false );
			attack.frames( film, r + 13, r + 14, r + 15, r );
			die = new Animation( 20, false );
			die.frames( film, r + 8, r + 9, r + 10, r + 11, r + 12, r + 11 );
			play( idle );
			resetColor();
		}

		@Override
		public void link( Char ch ){
			super.link( ch );
			if (ch instanceof Remembered) dress( ((Remembered) ch).look );
		}

		@Override
		public void resetColor(){
			super.resetColor();
			tint( 0.75f, 0.92f, 1f, 0.7f );
			alpha( 0.75f );
		}

		@Override
		public int blood(){ return 0xFFE0F0FF; }
	}
}
