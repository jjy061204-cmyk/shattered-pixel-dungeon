/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 진화형의 그림 — 원래 몬스터 그림 클래스를 물려받아 동작(빠르기·장 차례)은 그대로 두고 시트만 바꿈
 *  sprites/evolved/<이름>.png 는 한 줄이고 장 차례가 원래 시트와 같음 (tools/art-src/tamer_evo/evo.py)
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.Dart;
import com.watabou.noosa.MovieClip;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.Callback;
import com.watabou.utils.RectF;

public class EvolvedSprites {

	static TextureFilm film( CharSprite s, String name, int w, int h ){
		s.texture( "sprites/evolved/" + name + ".png" );
		return new TextureFilm( s.texture, w, h );
	}

	//동작의 빠르기·되풀이는 그대로, 장만 새 시트의 것으로
	static void set( MovieClip.Animation a, TextureFilm f, int... idx ){
		a.frames = new RectF[idx.length];
		for (int i = 0; i < idx.length; i++) a.frames[i] = f.get( idx[i] );
	}

	// ── 하수구 ──

	public static class PlagueRat extends RatSprite {
		public PlagueRat(){
			super();
			TextureFilm f = film( this, "plague_rat", 18, 16 );
			set( idle, f, 0, 0, 0, 1 );
			set( run, f, 6, 7, 8, 9, 10 );
			set( attack, f, 2, 3, 4, 5, 0 );
			set( die, f, 11, 12, 13, 14 );
			play( idle, true );
		}
		@Override public int blood(){ return 0xFF9AC83A; }
	}

	private static void snake( SnakeSprite s, TextureFilm f ){
		set( s.idle, f, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 3, 2, 1, 1 );
		set( s.run, f, 4, 5, 6, 7 );
		set( s.attack, f, 8, 9, 10, 9, 0 );
		set( s.die, f, 11, 12, 13 );
		s.play( s.idle, true );
	}
	public static class Cobra extends SnakeSprite {
		public Cobra(){ super(); snake( this, film( this, "cobra", 18, 13 ) ); }
	}
	public static class Python extends SnakeSprite {
		public Python(){ super(); snake( this, film( this, "python", 16, 14 ) ); }
	}

	public static class GnollArcher extends GnollSprite {
		private Animation shot;
		public GnollArcher(){
			super();
			TextureFilm f = film( this, "gnoll_archer", 20, 16 );
			set( idle, f, 0, 0, 0, 1, 0, 0, 1, 1 );
			set( run, f, 4, 5, 6, 7 );
			set( attack, f, 2, 3, 0 );
			set( die, f, 8, 9, 10 );
			shot = attack.clone();
			play( idle, true );
		}
		//화살이 닿을 때 공격이 끝남 (놀 투척병과 같은 방식)
		@Override
		public void attack( int cell ){
			if (Dungeon.level.adjacent( cell, ch.pos )){
				super.attack( cell );
				return;
			}
			((MissileSprite) parent.recycle( MissileSprite.class )).reset( this, cell, new Dart(), new Callback(){
				@Override public void call(){ ch.onAttackComplete(); }
			} );
			play( shot );
			turnTo( ch.pos, cell );
		}
		@Override
		public void onComplete( Animation anim ){
			if (anim == shot) idle();
			else super.onComplete( anim );
		}
	}

	public static class FiddlerCrab extends CrabSprite {
		public FiddlerCrab(){
			super();
			TextureFilm f = film( this, "fiddler_crab", 24, 18 );
			set( idle, f, 0, 1, 0, 2 );
			set( run, f, 3, 4, 5, 6 );
			set( attack, f, 7, 8, 9 );
			set( die, f, 10, 11, 12, 13 );
			play( idle, true );
		}
	}

	public static class PredatorSlime extends SlimeSprite {
		public PredatorSlime(){
			super();
			TextureFilm f = film( this, "predator_slime", 20, 16 );
			set( idle, f, 0, 1, 1, 0 );
			set( run, f, 0, 2, 3, 3, 2, 0 );
			set( attack, f, 2, 3, 4, 6, 5 );
			set( die, f, 0, 5, 6, 7 );
			play( idle, true );
		}
		@Override public int blood(){ return 0xFFF2A22A; }
	}

	// ── 감옥 ──

	public static class SkeletonWarrior extends SkeletonSprite {
		public SkeletonWarrior(){
			super();
			TextureFilm f = film( this, "skeleton_warrior", 18, 17 );
			set( idle, f, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1 );
			set( run, f, 2, 3, 4, 5, 6, 7 );
			set( attack, f, 8, 9, 10 );
			set( die, f, 11, 12, 13, 14 );
			play( idle, true );
		}
	}

	public static class DM150 extends DM100Sprite {
		public DM150(){
			super();
			TextureFilm f = film( this, "dm150", 18, 19 );
			set( idle, f, 0, 1 );
			set( run, f, 6, 7, 8, 9 );
			set( attack, f, 2, 3, 4, 0 );
			set( zap, f, 5, 5, 1 );
			set( die, f, 10, 11, 12, 13, 14, 15 );
			play( idle, true );
		}
	}

	public static class GuardCaptain extends GuardSprite {
		public GuardCaptain(){
			super();
			TextureFilm f = film( this, "guard_captain", 18, 19 );
			set( idle, f, 0, 0, 0, 1, 0, 0, 1, 1 );
			set( run, f, 2, 3, 4, 5, 6, 7 );
			set( attack, f, 8, 9, 10 );
			set( die, f, 11, 12, 13, 14 );
			play( idle, true );
		}
	}

	// ── 광산 ──

	private static void bat( BatSprite s, TextureFilm f ){
		set( s.idle, f, 0, 1 );
		set( s.run, f, 0, 1 );
		set( s.attack, f, 2, 3, 0, 1 );
		set( s.die, f, 4, 5, 6 );
		s.play( s.idle, true );
	}
	public static class GreatBat extends BatSprite {
		public GreatBat(){ super(); bat( this, film( this, "great_bat", 21, 17 ) ); }
	}
	public static class PrismBat extends BatSprite {
		public PrismBat(){ super(); bat( this, film( this, "prism_bat", 21, 19 ) ); }
	}

	private static void shaman( ShamanSprite s, TextureFilm f ){
		set( s.idle, f, 0, 0, 0, 1, 0, 0, 1, 1 );
		set( s.run, f, 4, 5, 6, 7 );
		set( s.attack, f, 2, 3, 0 );
		s.zap = s.attack.clone();
		set( s.die, f, 8, 9, 10 );
		s.play( s.idle, true );
	}
	public static class HighShaman extends ShamanSprite.Purple {
		public HighShaman(){ super(); shaman( this, film( this, "high_shaman", 22, 19 ) ); }
	}
	public static class BloodBishop extends ShamanSprite.Red {
		public BloodBishop(){ super(); shaman( this, film( this, "blood_bishop", 20, 20 ) ); }
	}
	public static class CrystalHighShaman extends ShamanSprite.Blue {
		public CrystalHighShaman(){
			super();
			boltType = MagicMissile.FROST;
			shaman( this, film( this, "crystal_high_shaman", 22, 21 ) );
		}
	}

	private static void spider( SpinnerSprite s, TextureFilm f ){
		set( s.idle, f, 0, 0, 0, 0, 0, 1, 0, 1 );
		set( s.run, f, 0, 2, 0, 3 );
		set( s.attack, f, 0, 4, 5, 0 );
		s.zap = s.attack.clone();
		set( s.die, f, 6, 7, 8, 9 );
		s.play( s.idle, true );
	}
	public static class SpiderQueen extends SpinnerSprite {
		public SpiderQueen(){ super(); spider( this, film( this, "spider_queen", 22, 18 ) ); }
		@Override public int blood(){ return 0xFFB48AE0; }
	}
	public static class WidowSpider extends SpinnerSprite {
		public WidowSpider(){ super(); spider( this, film( this, "widow_spider", 20, 18 ) ); }
	}
	public static class ThornSpider extends SpinnerSprite {
		public ThornSpider(){ super(); spider( this, film( this, "thorn_spider", 20, 18 ) ); }
		@Override public int blood(){ return 0xFF9ADCFF; }
	}

	public static class Spiderling extends MobSprite {
		public Spiderling(){
			super();
			perspectiveRaise = 0f;
			TextureFilm f = film( this, "spiderling", 11, 10 );
			idle = new Animation( 6, true );
			idle.frames( f, 0, 0, 0, 1 );
			run = new Animation( 15, true );
			run.frames( f, 0, 1, 0, 2 );
			attack = new Animation( 12, false );
			attack.frames( f, 0, 3, 0 );
			die = new Animation( 10, false );
			die.frames( f, 4, 5 );
			play( idle );
		}
		@Override public int blood(){ return 0xFFB48AE0; }
	}

	// ── 놀 제국 ──

	private static void gnoll( CharSprite s, TextureFilm f ){
		set( s.idle, f, 0, 0, 0, 1, 0, 0, 1, 1 );
		set( s.run, f, 4, 5, 6, 7 );
		set( s.attack, f, 2, 3, 0 );
		set( s.die, f, 8, 9, 10 );
		s.play( s.idle, true );
	}
	public static class GnollAssassin extends GnollEmpireSprites.Scout {
		public GnollAssassin(){ super(); gnoll( this, film( this, "gnoll_assassin", 22, 17 ) ); }
	}
	public static class JavelinCaptain extends GnollEmpireSprites.Javelineer {
		public JavelinCaptain(){
			super();
			gnoll( this, film( this, "javelin_captain", 20, 19 ) );
			cast = attack.clone();
		}
	}
	public static class SteelGnoll extends GnollEmpireSprites.ScrapGnoll {
		public SteelGnoll(){ super(); gnoll( this, film( this, "steel_gnoll", 18, 19 ) ); }
	}
	public static class GnollLegate extends GnollEmpireSprites.Centurion {
		public GnollLegate(){ super(); gnoll( this, film( this, "gnoll_legate", 18, 19 ) ); }
	}

	// ── 흡혈귀의 성 ──

	public static class RoyalGuard extends VampireCastleSprites.CastleKnight {
		public RoyalGuard(){
			super();
			TextureFilm f = film( this, "royal_guard", 22, 20 );
			set( idle, f, 0, 0, 0, 1, 0, 0 );
			set( run, f, 2, 3, 4, 5 );
			set( attack, f, 6, 7, 8, 0 );
			set( guard, f, 9, 10, 11 );
			set( die, f, 12, 13, 14, 15, 16 );
			play( idle, true );
		}
	}
	public static class VampireCountess extends VampireCastleSprites.VampireBride {
		public VampireCountess(){
			super();
			TextureFilm f = film( this, "vampire_countess", 18, 18 );
			set( idle, f, 0, 1, 2, 3 );
			set( run, f, 4, 5, 6, 7 );
			set( attack, f, 8, 9, 10 );
			set( kiss, f, 11, 12, 13, 14 );
			set( die, f, 15, 16, 17, 18, 19 );
			play( idle, true );
		}
	}
}
