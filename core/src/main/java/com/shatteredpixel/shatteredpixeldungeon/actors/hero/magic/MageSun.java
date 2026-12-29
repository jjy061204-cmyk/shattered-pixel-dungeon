/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 태양학파 (12-29, 사용자 요청): 마법을 시전할 때마다 머리 위의 작은 태양이 자라며 둘레를 태움. 언데드와 악마에게 강함
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.LinkedHashSet;

import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;

import static com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.*;

public class MageSun {

	//언데드와 악마에게 주는 태양 마법의 피해
	public static final float HOLY = 0.25f;
	static boolean unholy( Char ch ){ return Char.hasProp( ch, Char.Property.UNDEAD ) || Char.hasProp( ch, Char.Property.DEMONIC ); }

	private static boolean boss( Char ch ){ return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ); }
	private static boolean seen( int cell ){ return Dungeon.level.heroFOV[cell]; }
	private static void blind( Char ch, float turns ){ Buff.prolong( ch, Blindness.class, boss( ch ) ? Math.min( 2f, turns ) : turns ); }

	// ── 작은 태양: 태양 마법을 시전할 때마다 자라고, 한동안 시전하지 않으면 짐
	public static class Sunlet extends Buff {
		public static final int MAX = 3, TURNS = 6;
		{ type = buffType.POSITIVE; }
		private int size = 0, left = 0;
		private SheetFX look;
		private int shown = -1;

		public static int size( Hero hero ){
			Sunlet s = hero == null ? null : hero.buff( Sunlet.class );
			return s == null ? 0 : s.size;
		}

		static void grow( Hero hero ){
			Sunlet s = hero.buff( Sunlet.class );
			if (s == null){
				s = Buff.affect( hero, Sunlet.class );
				s.postpone( 1f );
			}
			s.size = Math.min( MAX, s.size + 1 );
			s.left = TURNS;
			s.fx( true );
			BuffIndicator.refreshHero();
		}

		private boolean noon(){ return target.buff( HighNoon.class ) != null; }
		int reach(){ return (size >= MAX ? 2 : 1) + (noon() ? 1 : 0); }
		public float power( int l ){ return (1f + 0.35f * l) * size * (noon() ? 1.5f : 1f) * MagusTalents.schoolMult( (Hero) target ) * bareMult( (Hero) target ); }

		@Override
		public boolean act(){
			Hero hero = (Hero) target;
			if (School.of( hero ) != School.SUN || size <= 0){
				detach();
				return true;
			}
			ArrayList<Char> hit = foesIn( area( hero.pos, reach() ) );
			for (Char ch : hit){
				if (seen( ch.pos )) new SheetFX( FxSheet.O_SCORCH ).at( MageFX.floor( ch.pos ) ).show();
				boolean was = ch.isAlive();
				strike( ch, Math.max( 1, Math.round( power( lvl( hero ) ) * (unholy( ch ) ? 1f + HOLY * MagusTalents.schoolMult( hero ) : 1f) ) ), School.SUN );
				if (was && !ch.isAlive()) MagusTalents.onSpellKill( hero, ch );
				else if (Random.Int( 5 ) == 0) blind( ch, 2f );
			}
			if (!hit.isEmpty()) Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.35f, 1.6f );
			if (!noon() && --left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.SUNLET; }
		@Override public String iconTextDisplay(){ return Integer.toString( size ); }
		@Override public float iconFadePercent(){ return noon() ? 0 : Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){ return Messages.get( this, "desc", size, MAX, reach(), Math.max( 1, Math.round( power( lvl( (Hero) target ) ) ) ), left ); }
		@Override public void fx( boolean on ){
			if (on && size > 0){
				if (look != null && look.parent != null && shown == size) return;
				if (look != null) look.killAndErase();
				shown = size;
				look = new SheetFX( size == 1 ? FxSheet.O_SUN0 : size == 2 ? FxSheet.O_SUN1 : FxSheet.O_SUN2 ).on( target.sprite, 0, -target.sprite.bodyHeight() / 2 - 9 - size ).loop().show();
			} else if (!on && look != null){ look.killAndErase(); look = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "size", size ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); size = b.getInt( "size" ); left = b.getInt( "left" ); }
	}

	//MageCast.begin
	static void onCast( Hero hero, MageSpell s ){
		if (s.school == School.SUN && s != MageSpell.SUN_EMBRACE) Sunlet.grow( hero );
	}

	static void cast( Hero hero, MageSpell s, int cell ){
		switch (s){
			case SUNBEAM:     beam( hero, cell ); break;
			case SUN_FLARE:   flare( hero ); break;
			case SUN_EMBRACE: embrace( hero ); break;
			case SUNBURST:    burst( hero, cell ); break;
			case SUNSPOT:     spot( hero, cell ); break;
			case HIGH_NOON:   noon( hero ); break;
			case PROMINENCE:  prominence( hero ); break;
			case SECOND_SUN:  Buff.append( hero, SecondSun.class ).set( cell ); Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.6f ); done( hero ); break;
			default:          done( hero );
		}
	}

	// ── 햇살: 실명한 적에게 더 큰 피해
	public static final float GLARE = 0.3f;
	private static void beam( final Hero hero, int cell ){
		final int at = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT ).collisionPos;
		final Char ch = Actor.findChar( at );
		final PointF from = hero.sprite.center(), to = foe( ch ) ? ch.sprite.center() : MageFX.middle( at );
		MageFX.streak( FxSheet.O_RAY, from, to, 6, 0.02f, 0.004f );
		Sample.INSTANCE.play( Assets.Sounds.RAY, 0.8f, 1.4f );
		MageFX.after( hero.sprite, 0.05f + 0.004f * PointF.distance( from, to ) / 6, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.O_HIT, to );
				if (foe( ch )) hurt( hero, ch, MageSpell.SUNBEAM, ch.buff( Blindness.class ) != null ? 1f + GLARE : 1f );
				else Dungeon.level.pressCell( at );
				done( hero );
			}
		} );
	}

	// ── 섬광: 2타일 안의 적의 눈을 멀게 함
	private static void flare( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.SUN_FLARE.range );
		new SheetFX( FxSheet.O_FLARE ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.8f );
		MageFX.after( hero.sprite, 0.16f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.7f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.SUN_FLARE, 1f )) blind( ch, 4f );
				done( hero );
			}
		} );
	}

	// ── 태양의 품: 떠 있는 작은 태양을 거두어 체력과 방어막으로
	public static final float EMBRACE_HEAL = 0.04f;
	public static int embraceShield( int lvl ){ return 2 + lvl / 2; }
	private static void embrace( final Hero hero ){
		final int size = Sunlet.size( hero );
		Buff.detach( hero, Sunlet.class );
		body( hero, FxSheet.O_EMBRACE );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.2f );
		MageFX.after( hero.sprite, 0.3f, new Callback() {
			@Override
			public void call(){
				int heal = Math.min( hero.HT - hero.HP, Math.round( hero.HT * EMBRACE_HEAL * size ) );
				if (heal > 0){
					hero.HP += heal;
					hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				}
				shield( hero, embraceShield( lvl( hero ) ) * size );
				done( hero );
			}
		} );
	}

	// ── 태양 폭발
	private static void burst( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		new SheetFX( FxSheet.O_BURST ).at( MageFX.floor( cell ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.9f, 1.1f );
		MageFX.after( hero.sprite, 0.2f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.9f );
				PixelScene.shake( 3, 0.4f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.SUNBURST, 1f )){
					burn( ch );
					blind( ch, 3f );
				}
				done( hero );
			}
		} );
	}

	// ── 흑점: 3턴 뒤, 또는 대상이 쓰러지는 순간 터짐
	private static void spot( final Hero hero, final int cell ){
		Char ch = Actor.findChar( cell );
		MageFX.play( FxSheet.O_HIT, cell );
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 1.5f );
		if (foe( ch )) Buff.affect( ch, Sunspot.class ).set();
		done( hero );
	}

	public static class Sunspot extends Buff {
		public static final int TURNS = 3;
		{ type = buffType.NEGATIVE; announced = true; }
		private int left = TURNS;
		private boolean gone = false;
		private SheetFX look;

		void set(){
			left = TURNS;
			postpone( 1f );
		}

		@Override
		public boolean act(){
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override
		public void detach(){
			boolean on = !gone && (left <= 0 || !target.isAlive());
			gone = true;
			super.detach();
			if (on) pop( target.pos, target );
		}

		//행동 하나가 다 끝난 다음 순간에 터짐 (쓰러지는 도중에 다른 피해가 끼어들지 않게)
		private static void pop( final int at, final Char main ){
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act(){
					Actor.remove( this );
					Hero hero = Dungeon.hero;
					if (hero == null || !hero.isAlive() || at < 0 || at >= Dungeon.level.length()) return true;
					if (seen( at )){
						new SheetFX( FxSheet.O_POP ).at( MageFX.floor( at ) ).lay();
						Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.9f, 1.2f );
						PixelScene.shake( 2, 0.3f );
					}
					for (Char ch : foesIn( area( at, 2 ) )) hurt( hero, ch, MageSpell.SUNSPOT, ch == main ? 1f : 0.7f );
					return true;
				}
			} );
		}

		@Override public int icon(){ return BuffIndicator.SUNSPOT; }
		@Override public String name(){ return MageSpell.SUNSPOT.title(); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( Dungeon.hero );
			return Messages.get( this, "desc", MageSpell.SUNSPOT.min( l ), MageSpell.SUNSPOT.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on && (look == null || look.parent == null)) look = new SheetFX( FxSheet.O_SPOT ).on( target.sprite, 0, -target.sprite.bodyHeight() / 2 - 8 ).loop().show();
			else if (!on && look != null){ look.killAndErase(); look = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}

	// ── 한낮: 작은 태양이 한껏 커진 채 지지 않음
	private static void noon( Hero hero ){
		Buff.affect( hero, HighNoon.class ).set();
		for (int i = 0; i < Sunlet.MAX; i++) Sunlet.grow( hero );
		new SheetFX( FxSheet.O_FLARE ).at( hero.sprite.center() ).fade( 0.6f ).show();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1f );
		done( hero );
	}

	public static class HighNoon extends MageArts.Aura {
		@Override protected int turns(){ return 8; }
		@Override protected MageSpell spell(){ return MageSpell.HIGH_NOON; }
		@Override public int icon(){ return BuffIndicator.SUNLET; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.7f, 0.5f ); }
	}

	// ── 홍염: 여덟 방향으로 뻗는 빛불길
	private static void prominence( final Hero hero ){
		final LinkedHashSet<Integer> cells = new LinkedHashSet<>();
		for (int n : PathFinder.NEIGHBOURS8){
			int c = hero.pos;
			for (int i = 0; i < MageSpell.PROMINENCE.range; i++){
				c += n;
				if (!Dungeon.level.insideMap( c ) || Dungeon.level.solid[c]) break;
				cells.add( c );
			}
		}
		new SheetFX( FxSheet.O_PROM ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.24f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.9f, 1f );
				PixelScene.shake( 3, 0.4f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.PROMINENCE, 1f )) burn( ch );
				done( hero );
			}
		} );
	}

	// ── 두 번째 태양: 한자리에 떠서 매 턴 둘레를 태우다, 마지막에 터짐. 한 번에 하나
	public static class SecondSun extends Buff {
		public static final int TURNS = 5, RADIUS = 2;
		public static final float LAST = 2f;
		{ type = buffType.POSITIVE; }
		private int cell, left, depth, branch;
		private MageFX.Patch ground, sun;

		void set( int cell ){
			for (SecondSun o : target.buffs( SecondSun.class )) if (o != this) o.detach();
			this.cell = cell;
			left = TURNS;
			depth = Dungeon.depth;
			branch = Dungeon.branch;
			fx( false );
			fx( true );
		}

		private boolean here(){ return depth == Dungeon.depth && branch == Dungeon.branch && cell > 0 && cell < Dungeon.level.length(); }

		@Override
		public boolean act(){
			if (!here() || left <= 0){
				detach();
				return true;
			}
			Hero hero = (Hero) target;
			boolean last = --left <= 0;
			ArrayList<Char> hit = foesIn( area( cell, RADIUS ) );
			if (last && seen( cell )){
				new SheetFX( FxSheet.O_BURST ).at( MageFX.floor( cell ) ).lay();
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.8f );
				PixelScene.shake( 3, 0.4f );
			} else if (!hit.isEmpty() && seen( cell )) Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.2f );
			for (Char ch : hit){
				if (!last && seen( ch.pos )) new SheetFX( FxSheet.O_SCORCH ).at( MageFX.floor( ch.pos ) ).show();
				if (hurt( hero, ch, MageSpell.SECOND_SUN, last ? LAST : 1f )) blind( ch, 2f );
			}
			if (last) detach();
			spend( TICK );
			return true;
		}

		@Override public String name(){ return MageSpell.SECOND_SUN.title(); }
		@Override public int icon(){ return BuffIndicator.SUNLET; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 1f, 0.7f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", left, MageSpell.SECOND_SUN.min( l ), MageSpell.SECOND_SUN.max( l ) );
		}
		@Override public void fx( boolean on ){
			if (on && here()){
				if (ground == null || ground.parent == null) ground = MageFX.Patch.lay( FxSheet.O_GROUND, cell, 0.9f );
				if (sun == null || sun.parent == null) sun = MageFX.Patch.over( FxSheet.O_BIG, cell, 24, 1f );
			} else if (!on){
				if (ground != null){ ground.end(); ground = null; }
				if (sun != null){ sun.end(); sun = null; }
			}
		}
		private static final String CELL = "cell", LEFT = "left", DEPTH = "depth", BRANCH = "branch";
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( CELL, cell ); b.put( LEFT, left ); b.put( DEPTH, depth ); b.put( BRANCH, branch ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); cell = b.getInt( CELL ); left = b.getInt( LEFT ); depth = b.getInt( DEPTH ); branch = b.getInt( BRANCH ); }
	}
}
