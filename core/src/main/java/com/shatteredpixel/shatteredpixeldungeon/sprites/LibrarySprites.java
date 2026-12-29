/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대한 도서관의 몹과 보스 그림 (tools/art-src/library/mobs.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.LibraryMobs;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.levels.LibraryLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.watabou.noosa.Game;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class LibrarySprites {

	//흩날리는 책장(종잇조각)
	public static class Page extends PixelParticle {
		public static final Emitter.Factory BURST = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((Page) emitter.recycle( Page.class )).reset( x, y );
			}
		};

		public Page(){
			super();
			acc.set( 0, 26 );
		}

		public void reset( float x, float y ){
			revive();
			this.x = x;
			this.y = y;
			color( Random.oneOf( 0xF4E8C8, 0xE0CC9C, 0xC8AC7C ) );
			left = lifespan = Random.Float( 0.5f, 1f );
			speed.polar( Random.Float( -PointF.PI, 0 ), Random.Float( 8, 26 ) );
			size( Random.Int( 2 ) == 0 ? 2 : 1 );
		}

		@Override
		public void update() {
			super.update();
			am = Math.min( 1, left / lifespan * 2 );
			speed.x += Random.Float( -2f, 2f );
		}
	}

	//잠식된 사서: 등불 대신 검은 잉크병을 든 사람
	public static class Librarian extends MobSprite {
		public Librarian(){
			super();
			texture( Assets.Sprites.LIB_LIBRARIAN );
			TextureFilm frames = new TextureFilm( texture, 14, 16 );

			idle = new Animation( 6, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0, 2, 2, 0, 1 );

			run = new Animation( 12, true );
			run.frames( frames, 3, 4, 5, 6, 7, 8 );

			attack = new Animation( 10, false );
			attack.frames( frames, 9, 10, 11 );

			die = new Animation( 8, false );
			die.frames( frames, 12, 13, 14 );

			play( idle );
		}

		@Override
		public int blood() { return 0xFF2A3058; }
	}

	//살아 있는 마도서: 눈과 같은 칸 배치, 푸른 룬 광선
	public static class Grimoire extends EyeSprite {

		private Animation closed, turning;

		public Grimoire(){
			super();
			texture( Assets.Sprites.LIB_GRIMOIRE );
			TextureFilm frames = new TextureFilm( texture, 16, 18 );

			closed = new Animation( 2, true );
			closed.frames( frames, 10, 10, 11 );

			turning = new Animation( 10, false );
			turning.frames( frames, 6, 5, 3, 4, 3, 4, 3, 4 );
		}

		//쪽을 넘겨 마법을 펼침
		public void turnPage( int cell ){
			turnTo( ch.pos, cell );
			play( turning );
			if (visible) Sample.INSTANCE.play( Assets.Sounds.READ, 1f, 1.1f );
		}

		@Override
		public void onComplete( Animation anim ) {
			super.onComplete( anim );
			if (anim == turning) idle();
		}

		private float glint = 0;

		@Override
		public void update() {
			super.update();
			if (!(ch instanceof LibraryMobs.Grimoire) || !alive) return;
			LibraryMobs.Grimoire g = (LibraryMobs.Grimoire) ch;
			//닿지 않는 적을 만나면 책을 덮음
			if (g.closed && (curAnim == idle || curAnim == run)) play( closed );
			else if (!g.closed && curAnim == closed) idle();
			//꽂혀 있던 책장이 푸르게 반짝임
			if (visible && g.bound() && g.shelf() >= 0 && (glint -= Game.elapsed) <= 0){
				glint = Random.Float( 0.5f, 0.9f );
				if (g.shelf() < Dungeon.level.length() && Dungeon.level.heroFOV[g.shelf()] && Dungeon.level.map[g.shelf()] == Terrain.BOOKSHELF) CellEmitter.get( g.shelf() ).burst( LibraryLevel.BlueFlame.MOTE, 1 );
			}
		}

		@Override
		protected Beam ray( PointF from, PointF to ) {
			Beam b = new Beam.DeathRay( from, to );
			b.hardlight( 0.35f, 0.85f, 1f );
			return b;
		}

		@Override
		public int blood() { return 0xFFE8D8B0; }

		@Override
		public void die() {
			super.die();
			emitter().burst( Page.BURST, 10 );
		}
	}

	//해골 필경사: 깃펜을 던짐
	public static class Scribe extends MobSprite {

		private int cellToAttack;

		public Scribe(){
			super();
			texture( Assets.Sprites.LIB_SCRIBE );
			TextureFilm frames = new TextureFilm( texture, 16, 16 );

			idle = new Animation( 2, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0, 1, 1 );

			run = new Animation( 12, true );
			run.frames( frames, 2, 3, 4, 5 );

			attack = new Animation( 12, false );
			attack.frames( frames, 0, 6, 7 );

			zap = attack.clone();

			die = new Animation( 10, false );
			die.frames( frames, 8, 9, 10 );

			play( idle );
		}

		@Override
		public void attack( int cell ) {
			if (!Dungeon.level.adjacent( cell, ch.pos )) {
				cellToAttack = cell;
				zap( cell );
			} else {
				super.attack( cell );
			}
		}

		@Override
		public void onComplete( Animation anim ) {
			if (anim == zap) {
				idle();
				((MissileSprite) parent.recycle( MissileSprite.class )).
						reset( this, cellToAttack, new Quill(), new Callback() {
							@Override
							public void call() {
								ch.onAttackComplete();
							}
						} );
				Sample.INSTANCE.play( Assets.Sounds.MISS, 0.7f, 1.4f );
			} else {
				super.onComplete( anim );
			}
		}

		@Override
		public int blood() { return 0xFF2A3058; }

		public static class Quill extends Item {
			{
				image = ItemSpriteSheet.STYLUS;
			}
		}
	}

	//책벌레: 리퍼 악마와 같은 칸 배치
	public static class Bookworm extends RipperSprite {
		public Bookworm(){
			super();
			texture( Assets.Sprites.LIB_WORM );
		}

		@Override
		public int blood() { return 0xFFD8D09A; }
	}

	//좀먹은 서가: 책벌레가 들끓는 책장 (움직이지 않음)
	public static class WormNest extends MobSprite {
		public WormNest(){
			super();
			texture( Assets.Sprites.LIB_NEST );
			TextureFilm frames = new TextureFilm( texture, 16, 16 );

			perspectiveRaise = 0.2f;

			idle = new Animation( 5, true );
			idle.frames( frames, 0, 0, 1, 2, 3, 2, 1 );
			run = idle.clone();
			attack = idle.clone();

			die = new Animation( 8, false );
			die.frames( frames, 4, 5, 6, 7 );

			play( idle );
		}

		@Override
		public void turnTo( int from, int to ){}

		@Override
		public int blood() { return 0xFFD8D09A; }
	}

	//거니는 서가: 다리가 돋은 책장
	public static class WalkingShelf extends MobSprite {
		private Animation braced, slamming;

		public WalkingShelf(){
			super();
			texture( Assets.Sprites.LIB_WALKER );
			TextureFilm frames = new TextureFilm( texture, 20, 22 );

			idle = new Animation( 3, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 2 );

			run = new Animation( 7, true );
			run.frames( frames, 3, 4, 5, 6 );

			attack = new Animation( 9, false );
			attack.frames( frames, 7, 8, 9 );

			braced = new Animation( 1, true );
			braced.frames( frames, 7 );

			//평타 동작을 그대로 쓰면 끝날 때 진짜 평타가 나가므로 따로 둠
			slamming = attack.clone();

			die = new Animation( 8, false );
			die.frames( frames, 10, 11, 12, 13 );

			play( idle );
		}

		//두 팔을 치켜들고 넘어질 자세
		public void brace(){ play( braced ); }

		//넘어지며 덮침
		public void slam(){ play( slamming ); }

		@Override
		public void onComplete( Animation anim ) {
			super.onComplete( anim );
			if (anim == slamming) idle();
		}

		@Override
		public int blood() { return 0xFF7A4A32; }

		@Override
		public void die() {
			super.die();
			emitter().burst( Page.BURST, 14 );
		}
	}

	//원시 정령 (바람·바위·번개): 원작 정령과 같은 칸 배치
	public static abstract class Primal extends MobSprite {

		protected abstract int row();
		protected abstract Emitter.Factory motes();
		protected float interval(){ return 0.12f; }

		private Emitter particles;

		public Primal(){
			super();
			texture( Assets.Sprites.LIB_PRIMAL );
			TextureFilm frames = new TextureFilm( texture, 12, 14 );
			int c = row() * 21;

			idle = new Animation( 10, true );
			idle.frames( frames, c, c + 1, c + 2 );

			run = new Animation( 12, true );
			run.frames( frames, c, c + 1, c + 3 );

			attack = new Animation( 15, false );
			attack.frames( frames, c + 4, c + 5, c + 6 );

			zap = attack.clone();

			die = new Animation( 15, false );
			die.frames( frames, c + 7, c + 8, c + 9, c + 10, c + 11, c + 12, c + 13, c + 12 );

			play( idle );
		}

		@Override
		public void link( Char ch ) {
			super.link( ch );
			if (particles == null){
				particles = emitter();
				particles.pour( motes(), interval() );
			}
		}

		@Override
		public void update() {
			super.update();
			if (particles != null) particles.visible = visible;
		}

		@Override
		public void die() {
			super.die();
			if (particles != null) particles.on = false;
		}

		@Override
		public void kill() {
			super.kill();
			if (particles != null) particles.killAndErase();
		}

		@Override
		public void onComplete( Animation anim ) {
			if (anim == zap) idle();
			super.onComplete( anim );
		}
	}

	public static class Gale extends Primal {
		@Override protected int row(){ return 0; }
		@Override protected Emitter.Factory motes(){ return Speck.factory( Speck.JET ); }
		@Override protected float interval(){ return 0.3f; }
		@Override public int blood(){ return 0xFFC8F0E0; }
	}

	public static class Boulder extends Primal {
		@Override protected int row(){ return 1; }
		@Override protected Emitter.Factory motes(){ return Speck.factory( Speck.DUST ); }
		@Override protected float interval(){ return 0.4f; }
		@Override public int blood(){ return 0xFFB08858; }
	}

	public static class Bolt extends Primal {
		@Override protected int row(){ return 2; }
		@Override protected Emitter.Factory motes(){ return com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle.STATIC; }
		@Override protected float interval(){ return 0.12f; }
		@Override public int blood(){ return 0xFFFFF0A0; }
	}

	//잠식된 도서관장: 공중에 떠서 마도서를 읽음
	public static class Keeper extends MobSprite {

		private Animation command;
		private Emitter shade;

		public Keeper(){
			super();
			texture( Assets.Sprites.LIB_KEEPER );
			TextureFilm frames = new TextureFilm( texture, 24, 24 );

			perspectiveRaise = 10 / 16f;   //조금 떠 있음
			shadowOffset = 1.0f;
			shadowHeight = 0.3f;
			shadowWidth = 0.7f;

			idle = new Animation( 7, true );
			idle.frames( frames, 0, 1, 2, 3, 4, 5 );

			run = new Animation( 10, true );
			run.frames( frames, 6, 7, 8, 9 );

			attack = new Animation( 12, false );
			attack.frames( frames, 10, 11, 12, 13, 14 );

			zap = attack.clone();

			command = new Animation( 8, false );
			command.frames( frames, 15, 16, 17, 18, 17, 18 );

			operate = command.clone();

			die = new Animation( 8, false );
			die.frames( frames, 19, 20, 21, 22, 23, 24 );

			play( idle );
		}

		//팔을 뻗어 서가를 부림
		public void command( int cell ){
			if (ch != null) turnTo( ch.pos, cell );
			play( command );
		}

		@Override
		public void link( Char ch ) {
			super.link( ch );
			if (shade == null){
				shade = emitter();
				shade.autoKill = false;
				shade.pour( ShadowParticle.UP, 0.25f );
			}
		}

		@Override
		public void update() {
			super.update();
			if (shade != null) shade.visible = visible && alive;
		}

		@Override
		public void onComplete( Animation anim ) {
			if (anim == command || anim == zap) idle();
			super.onComplete( anim );
		}

		@Override
		public void die() {
			super.die();
			if (shade != null) shade.on = false;
			emitter().burst( Page.BURST, 24 );
		}

		@Override
		public void kill() {
			super.kill();
			if (shade != null) shade.killAndErase();
		}

		@Override
		public int blood() { return 0xFF54287A; }
	}

	//종잇조각이 흩날림
	public static void pages( int cell, int n ){
		if (Dungeon.level.heroFOV[cell]) CellEmitter.center( cell ).burst( Page.BURST, n );
	}
}
