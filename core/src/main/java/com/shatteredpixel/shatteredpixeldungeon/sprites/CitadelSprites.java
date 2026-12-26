/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도의 기사단과 직업별 보스의 그림 (tools/art-src/citadel/people.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCommander;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.RectF;

public class CitadelSprites {

	//체력이 다해도 쓰러진 채 남아 있는 이 (기사와 직업별 보스)
	public interface Fallen { boolean downed(); }

	//무릎을 꿇고 쓰러진 채 남아 있을 수 있는 그림
	public static abstract class Kneeling extends MobSprite {

		protected Animation down;

		public void kneel(){
			play( down, true );
			//그 뒤에 숨이 끊기면 누운 채로 사라짐
			RectF last = down.frames[down.frames.length - 1];
			die = new Animation( 4, false );
			die.frames( last, last );
		}

		@Override
		public void link( Char ch ) {
			super.link( ch );
			if (ch instanceof Fallen && ((Fallen) ch).downed()) kneel();
		}

		//쓰러져 있는 동안에는 다른 동작을 하지 않음
		@Override
		public void idle() {
			if (ch instanceof Fallen && ((Fallen) ch).downed() && ch.isAlive()) play( down );
			else super.idle();
		}

		@Override
		public void onComplete( Animation anim ) {
			super.onComplete( anim );
			if (anim == zap) idle();
		}
	}

	// ───── 16x16 17장: 검을 든 기사 · 기사단장 (몸 = 흡혈귀 성의 호위 기사) ─────

	public static class Swordsman extends Kneeling {

		protected Animation guard;

		protected String sheet(){ return Assets.Sprites.CITADEL_SWORDSMAN; }

		public Swordsman(){
			super();
			texture( sheet() );
			TextureFilm frames = new TextureFilm( texture, 16, 16 );

			idle = new Animation( 2, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0 );
			run = new Animation( 9, true );
			run.frames( frames, 2, 3, 4, 5 );
			attack = new Animation( 12, false );
			attack.frames( frames, 6, 7, 8, 0 );
			zap = attack.clone();
			guard = new Animation( 14, false );
			guard.frames( frames, 9, 10, 11 );
			die = new Animation( 10, false );
			die.frames( frames, 12, 13, 14, 15, 16 );
			down = new Animation( 10, false );
			down.frames( frames, 12, 13, 14, 15, 16 );

			play( idle );
		}

		//방패로 막음
		public void block(){
			if (curAnim != die && curAnim != down) play( guard, true );
		}

		@Override
		public void onComplete( Animation anim ) {
			if (anim == guard) idle();
			else super.onComplete( anim );
		}
	}

	public static class Commander extends Swordsman {

		private Animation stance;

		@Override
		protected String sheet(){ return Assets.Sprites.CITADEL_COMMANDER; }

		public Commander(){
			super();
			TextureFilm frames = new TextureFilm( texture, 16, 16 );
			stance = new Animation( 3, true );
			stance.frames( frames, 11, 11, 10 );
		}

		public void guard(){ play( stance ); }

		@Override
		public void idle() {
			if (ch instanceof RoyalCommander && ((RoyalCommander) ch).guarding()) play( stance );
			else super.idle();
		}
	}

	// ───── 32x26 14장: 0·1 대기, 2~7 걷기, 8~10 공격, 11·12 시전, 13 쓰러짐 ─────

	private static abstract class Rows extends Kneeling {

		protected Rows( String sheet, int row ){
			super();
			texture( sheet );
			TextureFilm f = new TextureFilm( texture, 32, 26 );
			int o = row * 14;

			idle = new Animation( 2, true );
			idle.frames( f, o, o, o, o + 1, o, o, o + 1, o + 1 );
			run = new Animation( 15, true );
			run.frames( f, o + 2, o + 3, o + 4, o + 5, o + 6, o + 7 );
			attack = new Animation( 12, false );
			attack.frames( f, o + 9, o + 10, o + 8, o );
			zap = new Animation( 7, false );
			zap.frames( f, o + 11, o + 12, o + 12, o + 11, o );
			die = new Animation( 5, false );
			die.frames( f, o + 11, o + 13, o + 13 );
			down = new Animation( 1, true );
			down.frames( f, o + 13 );

			play( idle );
		}
	}

	public static class Halberdier extends Rows { public Halberdier(){ super( Assets.Sprites.CITADEL_KNIGHTS, 0 ); } }
	public static class Crossbow extends Rows { public Crossbow(){ super( Assets.Sprites.CITADEL_KNIGHTS, 1 ); } }

	public static class TowerArchmage extends Rows { public TowerArchmage(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 0 ); } }
	public static class GuildMaster extends Rows { public GuildMaster(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 1 ); } }
	public static class ElfArcher extends Rows { public ElfArcher(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 2 ); } }
	public static class ChosenHero extends Rows { public ChosenHero(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 3 ); } }
	public static class Saint extends Rows { public Saint(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 4 ); } }
	public static class Astrologer extends Rows { public Astrologer(){ super( Assets.Sprites.CITADEL_CHAMPIONS, 6 ); } }

	// ───── 비룡 (30x26 11장 x 2줄: 0줄 용기사가 탄 것, 1줄 빈 비룡). 와이번 차례 그대로 ─────

	public static class Wyvern extends MobSprite {

		public Wyvern(){
			super();
			texture( Assets.Sprites.CITADEL_WYVERN );
			beast( this, 11 );
			play( idle );
		}

		static void beast( MobSprite s, int o ){
			TextureFilm f = new TextureFilm( s.texture, 30, 26 );
			s.idle = new Animation( 5, true );
			s.idle.frames( f, o, o + 1, o + 2, o + 3 );
			s.run = new Animation( 10, true );
			s.run.frames( f, o, o + 1, o + 2, o + 3 );
			s.attack = new Animation( 12, false );
			s.attack.frames( f, o + 4, o + 5, o + 6, o + 7 );
			s.zap = s.attack.clone();
			s.die = new Animation( 8, false );
			s.die.frames( f, o + 8, o + 9, o + 10 );
		}

		@Override
		public void onComplete( Animation anim ) {
			super.onComplete( anim );
			if (anim == zap) idle();
		}
	}

	//용기사: 타고 있다가 두 번째 국면에 뛰어내림
	public static class Dragoon extends Rows {

		public Dragoon(){
			super( Assets.Sprites.CITADEL_CHAMPIONS, 5 );
			ground = new Animation[]{ idle, run, attack, zap, die };
			mount();
		}

		private final Animation[] ground;
		private boolean mounted = false;

		private void mount(){
			mounted = true;
			texture( Assets.Sprites.CITADEL_WYVERN );
			Wyvern.beast( this, 0 );
			play( idle, true );
		}

		public void dismount(){
			if (!mounted) return;
			mounted = false;
			texture( Assets.Sprites.CITADEL_CHAMPIONS );
			idle = ground[0];
			run = ground[1];
			attack = ground[2];
			zap = ground[3];
			die = ground[4];
			play( idle, true );
			if (ch != null){
				place( ch.pos );
				if (visible) emitter().burst( Speck.factory( Speck.DUST ), 6 );
			}
		}

		@Override
		public void link( Char ch ) {
			super.link( ch );
			if (ch instanceof Champion && ((Champion) ch).second()){
				dismount();
				if (((Champion) ch).downed()) kneel();
			}
		}
	}

	// ───── 성녀의 빛의 구슬 ─────

	public static class Orb extends MobSprite {

		public Orb(){
			super();
			texture( Assets.Sprites.CITADEL_ORB );
			TextureFilm f = new TextureFilm( texture, 12, 14 );
			idle = new Animation( 5, true );
			idle.frames( f, 0, 1, 2, 3 );
			run = idle.clone();
			attack = idle.clone();
			die = new Animation( 8, false );
			die.frames( f, 4, 5 );
			play( idle );
		}

		@Override
		public int blood() { return 0xFFFFE58A; }
	}
}
