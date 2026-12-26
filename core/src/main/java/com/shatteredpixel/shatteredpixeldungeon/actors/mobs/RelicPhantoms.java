/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가의 유물이 불러내는 허상 둘 (12-26): 그림자 망토의 '남겨 둔 그림자'와 풍요의 뿔의 '만찬'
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicalSleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.CityLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MobSprite;
import com.watabou.utils.BArray;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

import java.util.HashSet;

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
			s.left = TURNS;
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

	// ───────────────────────── 풍요의 뿔: 만찬 ─────────────────────────

	public static class Feast extends Lure {

		public static final int TURNS = 30;
		public static final int REACH = 8;       //냄새가 퍼지는 거리

		{
			spriteClass = FeastSprite.class;
			HP = HT = 8;
		}

		private final HashSet<Integer> eaters = new HashSet<>();

		//먹을 줄 아는 적: 언데드·무기물이 아니고 우두머리가 아닌 것
		public static boolean hungry( Mob m ){
			return m.alignment == Alignment.ENEMY && m.isAlive() && m.state != m.PASSIVE
					&& !hasProp( m, Property.UNDEAD ) && !hasProp( m, Property.INORGANIC )
					&& !hasProp( m, Property.BOSS ) && !hasProp( m, Property.MINIBOSS ) && !hasProp( m, Property.IMMOVABLE );
		}

		public static Feast serve( int cell, int bites ){
			Feast f = new Feast();
			f.left = TURNS;
			f.HP = f.HT = bites;
			f.pos = cell;
			GameScene.add( f );
			CellEmitter.get( cell ).burst( Speck.factory( Speck.STEAM ), 5 );
			PathFinder.buildDistanceMap( cell, BArray.or( Dungeon.level.passable, Dungeon.level.avoid, null ), REACH );
			for (Mob m : Dungeon.level.mobs){
				if (hungry( m ) && PathFinder.distance[m.pos] < Integer.MAX_VALUE){
					m.aggro( f );
					if (m.sprite != null && Dungeon.level.heroFOV[m.pos]) m.sprite.emitter().burst( Speck.factory( Speck.HEART ), 2 );
				}
			}
			return f;
		}

		@Override
		public void damage( int dmg, Object src ){
			if (!isAlive()) return;
			//적이 '때린' 만큼이 아니라 한 입씩 줄어듦
			if (src instanceof Mob && hungry( (Mob) src )){
				eaters.add( ((Mob) src).id() );
				if (sprite != null && sprite.visible) Sample.INSTANCE.play( Assets.Sounds.EAT, 0.6f, 1.2f );
			}
			HP--;
			if (sprite instanceof FeastSprite) ((FeastSprite) sprite).left( HP / (float) HT );
			if (HP <= 0) die( src );
		}

		@Override
		public void die( Object cause ){
			//상을 비운 적들은 배가 불러 그 자리에서 잠듦
			boolean slept = false;
			for (int id : eaters){
				Actor a = Actor.findById( id );
				if (!(a instanceof Mob) || !hungry( (Mob) a )) continue;
				Mob m = (Mob) a;
				m.enemy = null;
				Buff.affect( m, MagicalSleep.class );
				if (m.sprite != null && Dungeon.level.heroFOV[m.pos]) m.sprite.centerEmitter().start( Speck.factory( Speck.NOTE ), 0.3f, 3 );
				slept = true;
			}
			if (slept){
				Sample.INSTANCE.play( Assets.Sounds.LULLABY, 0.7f );
				GLog.p( Messages.get( this, "asleep" ) );
			}
			super.die( cause );
		}

		private static final String EATERS = "eaters";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			int[] ids = new int[eaters.size()];
			int i = 0;
			for (int id : eaters) ids[i++] = id;
			bundle.put( EATERS, ids );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			eaters.clear();
			for (int id : bundle.getIntArray( EATERS )) eaters.add( id );
		}
	}

	//tools/art-src/collector/feast.py — 원작 음식 도트를 모아 차린 상 (가득 · 절반 · 부스러기)
	public static class FeastSprite extends MobSprite {

		private final Animation[] looks = new Animation[3];

		public FeastSprite(){
			super();
			texture( Assets.Sprites.FEAST );
			TextureFilm film = new TextureFilm( texture, 24, 16 );
			for (int i = 0; i < 3; i++){
				looks[i] = new Animation( 1, true );
				looks[i].frames( film, i );
			}
			idle = looks[0];
			run = attack = idle;
			die = new Animation( 1, false );
			die.frames( film, 2 );
			perspectiveRaise = 3 / 16f;
			play( idle );
		}

		public void left( float part ){
			idle = looks[part > 0.6f ? 0 : part > 0.25f ? 1 : 2];
			run = attack = idle;
			play( idle );
		}

		@Override
		public void link( Char ch ){
			super.link( ch );
			renderShadow = false;
			left( ch.HP / (float) Math.max( 1, ch.HT ) );
		}

		@Override
		public void turnTo( int from, int to ){}

		@Override
		public int blood(){ return 0xFFC89050; }
	}
}
