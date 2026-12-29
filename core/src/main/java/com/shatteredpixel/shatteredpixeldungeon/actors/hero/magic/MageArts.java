/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 상급 마법 서른둘 (12-26, 사용자 요청): 보스를 처치할 때마다 학파마다 둘씩 열림. 공용 도움 함수는 MageCast에 있음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.sprites.WaterCloneSprite;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.EarthParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SnowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.StoneGiantSprite;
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

import static com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.*;

public class MageArts {

	//서리 갑옷의 방어막
	public static int frostArmor( int lvl ){ return 8 + 2 * lvl; }

	//자신에게 쓰는 마법의 발밑 마법진 짙기 (제 그림이 바닥을 채우면 0)
	static float circle( MageSpell s ){
		switch (s){
			case LONG_NIGHT: return 0.8f;
			case BLADE_STORM: case WIND_GUARD: case STAR_VOLLEY: return 0.5f;
			default: return 0;
		}
	}

	static void cast( Hero hero, MageSpell s, int cell ){
		switch (s){
			case DETONATE:      detonate( hero, cell ); break;
			case FLAME_CLOAK:   Buff.detach( hero, Burning.class ); aura( hero, FlameCloak.class ); Sample.INSTANCE.play( Assets.Sounds.BURNING ); done( hero ); break;
			case INFERNO:       inferno( hero ); break;
			case PHOENIX:       phoenix( hero, cell ); break;
			case ICICLE:        icicle( hero, cell ); break;
			case FROST_ARMOR:   aura( hero, FrostArmor.class ); shield( hero, frostArmor( lvl( hero ) ) ); body( hero, FxSheet.I_GUARD ); Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1.4f ); done( hero ); break;
			case GLACIER:       glacier( hero, cell ); break;
			case ABSOLUTE_ZERO: absoluteZero( hero ); break;
			case THUNDER_MARK:  thunderMark( hero, cell ); break;
			case OVERCHARGE:    aura( hero, Overcharge.class ); body( hero, FxSheet.S_SURGE ); Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.8f, 1.3f ); done( hero ); break;
			case THUNDER_SPEAR: thunderSpear( hero, cell ); break;
			case THUNDERCLOUD:  zone( hero, s, cell ); Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 0.6f ); done( hero ); break;
			case STONE_SPIKES:  stoneSpikes( hero, cell ); break;
			case QUICKSAND:     zone( hero, s, cell ); Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 0.7f ); done( hero ); break;
			case LANDSLIDE:     landslide( hero, cell ); break;
			case STONE_GIANT:   StoneGiant.raise( hero, cell ); done( hero ); break;
			case IRON_CHAIN:    ironChain( hero, cell ); break;
			case BLADE_FAN:     bladeFan( hero, cell ); break;
			case GREATSWORD:    greatsword( hero, cell ); break;
			case BLADE_STORM:   aura( hero, BladeStorm.class ); Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.9f ); done( hero ); break;
			case UPDRAFT:       updraft( hero, cell ); break;
			case WIND_GUARD:    aura( hero, WindGuard.class ); Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.1f ); done( hero ); break;
			case THOUSAND_CUTS: thousandCuts( hero, cell ); break;
			case STORM_EYE:     aura( hero, StormEye.class ); new SheetFX( FxSheet.W_EYE ).at( MageFX.floor( hero.pos ) ).lay(); Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.5f ); done( hero ); break;
			case STAR_VOLLEY:   starVolley( hero ); break;
			case NEBULA:        zone( hero, s, cell ); Constellation.raise( hero, cell ); Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.6f ); done( hero ); break;
			case PENTAGRAM:     pentagram( hero, cell ); break;
			case BLACK_HOLE:    blackHole( hero, cell ); break;
			case CONTAGION:     contagion( hero, cell ); break;
			case SHADE_VEIL:    body( hero, FxSheet.D_VEIL ); Buff.prolong( hero, Invisibility.class, VEIL_TURNS ); Sample.INSTANCE.play( Assets.Sounds.MELD ); done( hero ); break;
			case SOUL_REAP:     soulReap( hero, cell ); break;
			case LONG_NIGHT:    longNight( hero ); break;
			case BUBBLE:        bubble( hero, cell ); break;
			case WATER_CLONE:   WaterClone.raise( hero, cell ); done( hero ); break;
			case MAELSTROM:     wet( area( cell, Zone.RADIUS ) ); zone( hero, s, cell ); Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.5f ); done( hero ); break;
			case WATER_DRAGON:  waterDragon( hero, cell ); break;
			default:            done( hero );
		}
	}

	private static final float VEIL_TURNS = 6f;

	private static boolean boss( Char ch ){ return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ); }

	//곧게 뻗는 길: 벽을 만날 때까지 range타일. wide면 양옆 한 타일까지
	static ArrayList<Integer> lane( Hero hero, int cell, int range, boolean wide ){ return lane( hero, cell, range, wide ? 1 : 0 ); }

	//half: 양옆으로 몇 타일까지
	static ArrayList<Integer> lane( Hero hero, int cell, int range, int half ){
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID );
		ArrayList<Integer> mid = new ArrayList<>( b.subPath( 1, Math.max( 1, Math.min( range, b.dist ) ) ) );
		if (half <= 0) return mid;
		int w = Dungeon.level.width(), dx = Math.abs( cell % w - hero.pos % w ), dy = Math.abs( cell / w - hero.pos / w ), side = dx >= dy ? w : 1;
		LinkedHashSet<Integer> all = new LinkedHashSet<>( mid );
		for (int c : mid) for (int sg = -1; sg <= 1; sg += 2) for (int k = 1; k <= half; k++){
			int n = c + sg * k * side;
			if (n <= 0 || n >= Dungeon.level.length() || Dungeon.level.solid[n]) break;
			if (n != hero.pos) all.add( n );
		}
		return new ArrayList<>( all );
	}

	private static void ignite( Iterable<Integer> cells ){
		for (int c : cells) if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, Fire.class ) );
	}

	private static boolean seen( int cell ){ return Dungeon.level.heroFOV[cell]; }

	// ─────────────────────────────── 화염학파

	//발화: 몸에 붙은 불을 한꺼번에 터뜨림. 불타던 적이면 더 넓고 세게 터지고 불이 꺼짐
	private static void detonate( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		final boolean lit = ch != null && ch.buff( Burning.class ) != null;
		MageFX.play( FxSheet.F_CORE, cell );
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 1.4f );
		MageFX.after( hero.sprite, 0.24f, new Callback() {
			@Override
			public void call(){
				ArrayList<Integer> cells = area( cell, lit ? 2 : 1 );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 1.1f );
				PixelScene.shake( lit ? 3 : 2, 0.3f );
				for (int c : cells) if (seen( c )) CellEmitter.get( c ).burst( FlameParticle.FACTORY, 3 );
				for (Char o : foesIn( cells )){
					boolean alive = hurt( hero, o, MageSpell.DETONATE, (o == ch ? 1f : 0.7f) * (lit ? 1.3f : 1f) );
					if (alive && o == ch && lit) Buff.detach( o, Burning.class );
					else if (alive) burn( o );
				}
				done( hero );
			}
		} );
	}

	//작열 지대: 발밑에서 불의 파도가 밀려 나가고, 그 자리가 잠시 타오름
	private static void inferno( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.INFERNO.range );
		new SheetFX( FxSheet.F_INFERNO ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.7f );
		MageFX.after( hero.sprite, 0.3f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.8f );
				PixelScene.shake( 3, 0.4f );
				ignite( cells );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.INFERNO, 1f )) burn( ch );
				for (int c : cells) if (c != hero.pos && Dungeon.level.distance( c, hero.pos ) <= 2) GameScene.add( Blob.seed( c, 4, FlameWall.class ) );
				FlameWall fire = (FlameWall) Dungeon.level.blobs.get( FlameWall.class );
				if (fire != null) fire.power = lvl( hero );
				done( hero );
			}
		} );
	}

	//불사조: 길 위의 모든 것을 태우고, 태운 적마다 시전자에게 생기를 돌려줌
	private static void phoenix( final Hero hero, int cell ){
		final ArrayList<Integer> mid = lane( hero, cell, MageSpell.PHOENIX.range, false ), cells = lane( hero, cell, MageSpell.PHOENIX.range, true );
		final int end = mid.get( mid.size() - 1 );
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.8f );
		final PointF from = hero.sprite.center();
		float all = PointF.distance( from, MageFX.middle( end ) ) / PHOENIX_SPEED;
		//새가 지나가는 순간마다 하나씩 불탐
		final ArrayList<Char> foes = foesIn( cells );
		for (final Char ch : foes) MageFX.after( hero.sprite, Math.min( 0.95f * all, PointF.distance( from, ch.sprite.center() ) / PHOENIX_SPEED ), new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 1.2f );
				if (seen( ch.pos )) CellEmitter.get( ch.pos ).burst( FlameParticle.FACTORY, 8 );
				if (hurt( hero, ch, MageSpell.PHOENIX, 1f )) burn( ch );
			}
		} );
		MageFX.fly( FxSheet.F_PHOENIX, hero.sprite, end, PHOENIX_SPEED, 0xFFB040, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.F_BURST, end );
				PixelScene.shake( 3, 0.4f );
				ignite( cells );
				heal( hero, Math.round( hero.HT * Math.min( 0.15f, 0.05f * foes.size() ) ) );
				done( hero );
			}
		} );
	}

	private static final float PHOENIX_SPEED = 230f;

	private static void heal( Hero hero, int amount ){
		amount = Math.min( hero.HT - hero.HP, amount );
		if (amount <= 0) return;
		hero.HP += amount;
		hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amount ), FloatingText.HEALING );
	}

	// ─────────────────────────────── 빙결학파

	private static void icicle( final Hero hero, final int cell ){
		final PointF at = MageFX.floor( cell );
		final FxSheet[] spikes = { FxSheet.I_SPIKE_A, FxSheet.I_SPIKE_B, FxSheet.I_SPIKE_C };
		MageFX.fall( FxSheet.I_FALL, at, 0.05f, 0.2f, 110, 0, 0, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.I_HIT, at );
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 0.9f );
				PixelScene.shake( 2, 0.25f );
				ArrayList<Integer> cells = area( cell, 1 );
				for (int c : cells) if (c != cell && seen( c ) && Random.Int( 3 ) > 0){
					PointF p = MageFX.floor( c );
					p.offset( Random.Float( -2, 2 ), Random.Float( 2, 5 ) );
					new SheetFX( spikes[Random.Int( 3 )] ).at( p ).delay( 0.02f + Random.Float( 0.08f ) ).show();
					CellEmitter.get( c ).burst( SnowParticle.FACTORY, 1 );
				}
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.ICICLE, ch.pos == cell ? 1f : 0.6f )) chill( ch, 5f );
				done( hero );
			}
		} );
	}

	//빙하: 앞으로 밀고 나가는 얼음 봉우리
	private static void glacier( final Hero hero, int cell ){
		final ArrayList<Integer> mid = lane( hero, cell, MageSpell.GLACIER.range, false ), cells = lane( hero, cell, MageSpell.GLACIER.range, true );
		final FxSheet[] spikes = { FxSheet.I_SPIKE_A, FxSheet.I_SPIKE_B, FxSheet.I_SPIKE_C };
		for (int c : cells) if (seen( c )){
			boolean main = mid.contains( c );
			//봉우리는 두 타일마다, 사이와 옆은 작은 가시
			boolean peak = main && mid.indexOf( c ) % 2 == 1 || main && c == mid.get( mid.size() - 1 );
			PointF p = MageFX.floor( c );
			p.offset( Random.Float( -2, 2 ), Random.Float( 2, 5 ) );
			SheetFX s = new SheetFX( peak ? FxSheet.I_TUSK : spikes[Random.Int( 3 )] );
			s.flipHorizontal = Random.Int( 2 ) == 0;
			s.at( p ).delay( 0.035f * Dungeon.level.distance( hero.pos, c ) + (main ? 0 : 0.05f) ).show();
			CellEmitter.get( c ).burst( SnowParticle.FACTORY, 1 );
		}
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 0.6f );
		Sample.INSTANCE.playDelayed( Assets.Sounds.SHATTER, 0.18f, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.3f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 3, 0.4f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.GLACIER, 1f )){
					chill( ch, 5f );
					Buff.prolong( ch, Roots.class, 3f );
				}
				done( hero );
			}
		} );
	}

	//절대 영도: 이미 한기에 걸린 적은 그대로 얼어붙음
	private static void absoluteZero( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.ABSOLUTE_ZERO.range );
		new SheetFX( FxSheet.I_ZERO ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.8f );
		MageFX.after( hero.sprite, 0.26f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 0.6f );
				PixelScene.shake( 3, 0.4f );
				GameScene.flash( 0x30C8F0FF );
				for (Char ch : foesIn( cells )){
					boolean cold = ch.buff( Chill.class ) != null || ch.buff( Frost.class ) != null;
					if (!hurt( hero, ch, MageSpell.ABSOLUTE_ZERO, 1f )) continue;
					if (cold && !boss( ch ) && !ch.isImmune( Frost.class )){
						Buff.affect( ch, Frost.class, 4f );
						if (seen( ch.pos )) MageFX.play( FxSheet.I_FREEZE, MageFX.floor( ch.pos ) );
					} else chill( ch, 6f );
				}
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 뇌전학파

	private static void thunderMark( final Hero hero, int cell ){
		final Char ch = Actor.findChar( cell );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.6f );
		if (foe( ch )) Buff.affect( ch, ThunderMark.class ).set();
		done( hero );
	}

	//벼락 표식: 머리 위의 표식이 매 턴 벼락을 부름
	public static class ThunderMark extends Buff {
		public static final int TURNS = 3;
		{ type = buffType.NEGATIVE; announced = true; }
		private int left = 0;
		private SheetFX mark;

		void set(){
			left = TURNS;
			postpone( 1f );
		}

		@Override
		public boolean act(){
			if (seen( target.pos )){
				new SheetFX( FxSheet.S_STRIKE ).at( MageFX.floor( target.pos ) ).show();
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 1.2f );
			}
			hurt( Dungeon.hero, target, MageSpell.THUNDER_MARK, 1f );
			if (--left <= 0 || !target.isAlive()) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.MARK; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.9f, 0.3f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( Dungeon.hero );
			return Messages.get( this, "desc", MageSpell.THUNDER_MARK.min( l ), MageSpell.THUNDER_MARK.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on && (mark == null || mark.parent == null)) mark = new SheetFX( FxSheet.S_BRAND ).on( target.sprite, 0, -target.sprite.bodyHeight() / 2 - 7 ).loop().show();
			else if (!on && mark != null){ mark.killAndErase(); mark = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}

	private static void thunderSpear( final Hero hero, int cell ){
		final ArrayList<Integer> cells = lane( hero, cell, MageSpell.THUNDER_SPEAR.range, false );
		final int end = cells.get( cells.size() - 1 );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 1f, 1.4f );
		MageFX.fly( FxSheet.S_SPEAR, hero.sprite, end, 460f, 0xFFE860, new Callback() {
			@Override
			public void call(){
				MageFX.zap( hero.sprite.center(), MageFX.middle( end ) );
				MageFX.play( FxSheet.S_HIT, end );
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 1f, 0.8f );
				PixelScene.shake( 2, 0.3f );
				for (Char ch : foesIn( cells )){
					shock( ch );
					if (hurt( hero, ch, MageSpell.THUNDER_SPEAR, 1f ) && !boss( ch )) Buff.prolong( ch, Paralysis.class, 2f );
				}
				done( hero );
			}
		} );
	}

	//MageCast.begin: 과전류가 흐르는 동안 마법을 시전할 때마다 가장 가까운 적이 감전됨
	static void onCast( Hero hero, MageSpell s ){
		if (s == MageSpell.OVERCHARGE || hero.buff( Overcharge.class ) == null) return;
		Char near = null;
		for (Char ch : visibleFoes( hero )) if (near == null || Dungeon.level.distance( hero.pos, ch.pos ) < Dungeon.level.distance( hero.pos, near.pos )) near = ch;
		if (near == null) return;
		MageFX.zap( hero.sprite.center(), near.sprite.center() );
		shock( near );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 1.5f );
		hurt( hero, near, MageSpell.OVERCHARGE, 1f );
	}

	// ─────────────────────────────── 대지학파

	private static void stoneSpikes( final Hero hero, int cell ){
		final ArrayList<Integer> cells = lane( hero, cell, MageSpell.STONE_SPIKES.range, false );
		for (int c : cells) if (seen( c )){
			PointF p = MageFX.floor( c );
			p.offset( Random.Float( -1.5f, 1.5f ), 3 );
			SheetFX s = new SheetFX( Random.Int( 2 ) == 0 ? FxSheet.E_SPIKE_A : FxSheet.E_SPIKE_B );
			s.flipHorizontal = Random.Int( 2 ) == 0;
			s.at( p ).delay( 0.045f * (Dungeon.level.distance( hero.pos, c ) - 1) ).show();
			CellEmitter.bottom( c ).burst( EarthParticle.FACTORY, 3 );
		}
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.9f, 1.3f );
		MageFX.after( hero.sprite, 0.24f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 1, 0.3f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.STONE_SPIKES, 1f )) Buff.prolong( ch, Cripple.class, 5f );
				done( hero );
			}
		} );
	}

	private static void landslide( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, MageSpell.LANDSLIDE.range, 70, FxSheet.E_SLIDE, FxSheet.E_SLIDE );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.7f );
		PixelScene.shake( 3, 0.7f );
		MageFX.after( hero.sprite, 0.34f, new Callback() {
			@Override
			public void call(){
				for (int c : cone.cells) if (seen( c ) && Random.Int( 3 ) == 0) CellEmitter.center( c ).burst( Speck.factory( Speck.ROCK ), 1 );
				ArrayList<Char> hit = farFirst( hero, foesIn( cone.cells ) );
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.LANDSLIDE, 1f )){
					push( ch, hero.pos, 2 );
					Buff.prolong( ch, Cripple.class, 4f );
				}
				done( hero );
			}
		} );
	}

	//먼 적부터 밀어야 서로 막지 않음
	static ArrayList<Char> farFirst( final Hero hero, ArrayList<Char> list ){
		java.util.Collections.sort( list, new java.util.Comparator<Char>() {
			@Override
			public int compare( Char a, Char o ){ return Dungeon.level.distance( hero.pos, o.pos ) - Dungeon.level.distance( hero.pos, a.pos ); }
		} );
		return list;
	}

	//바위 거인: 한동안 함께 싸우다 무너짐. 한 번에 하나
	public static class StoneGiant extends NPC {
		public static final int TURNS = 25;
		{
			spriteClass = StoneGiantSprite.class;
			alignment = Alignment.ALLY;
			state = HUNTING;
			intelligentAlly = true;
			properties.add( Property.INORGANIC );
			immunities.add( AllyBuff.class );
			actPriority = MOB_PRIO + 1;
		}
		private int left = TURNS, power = 0;

		public static int health( int lvl ){ return 40 + 9 * lvl; }

		static void raise( Hero hero, int cell ){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof StoneGiant) ((StoneGiant) m).crumble();
			StoneGiant g = new StoneGiant();
			g.power = lvl( hero );
			g.HP = g.HT = health( g.power );
			g.defenseSkill = (hero.lvl + 4) / 2;
			g.pos = cell;
			GameScene.add( g, 1f );
			Dungeon.level.occupyCell( g );
			MageFX.circle( cell, School.EARTH );
			CellEmitter.bottom( cell ).burst( EarthParticle.FACTORY, 14 );
			CellEmitter.center( cell ).burst( Speck.factory( Speck.ROCK ), 5 );
			Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.7f );
			PixelScene.shake( 3, 0.5f );
		}

		private void crumble(){
			if (seen( pos )){
				CellEmitter.center( pos ).burst( Speck.factory( Speck.ROCK ), 6 );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.2f );
			}
			destroy();
			if (sprite != null) sprite.die();
		}

		@Override
		protected boolean act(){
			if (left-- <= 0){
				crumble();
				return true;
			}
			return super.act();
		}

		@Override public int attackSkill( Char target ){ return 2 * defenseSkill + 8; }
		@Override public int attackProc( Char enemy, int damage ){
			if (enemy instanceof Mob) ((Mob) enemy).aggro( this );
			return super.attackProc( enemy, damage );
		}
		@Override public int damageRoll(){
			return Math.round( Random.NormalIntRange( MageSpell.STONE_GIANT.min( power ), MageSpell.STONE_GIANT.max( power ) ) * MagusTalents.damageMult( Dungeon.hero, MageSpell.STONE_GIANT ) );
		}
		@Override public int drRoll(){ return super.drRoll() + Random.NormalIntRange( power / 2, 3 + 2 * power ); }
		@Override public String description(){ return Messages.get( this, "desc", Math.max( 0, left ) ); }

		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); b.put( "power", power ); b.put( "evade", defenseSkill ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); power = b.getInt( "power" ); defenseSkill = b.getInt( "evade" ); }
	}

	// ─────────────────────────────── 강철학파

	private static void ironChain( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		final PointF from = hero.sprite.center(), to = ch.sprite.center();
		MageFX.streak( FxSheet.T_CHAIN, from, to, 8, 0, 0.009f );
		Sample.INSTANCE.play( Assets.Sounds.CHAINS );
		MageFX.after( hero.sprite, 0.22f, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.T_HIT, to );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STAB );
				if (hurt( hero, ch, MageSpell.IRON_CHAIN, 1f )){
					int d = Dungeon.level.distance( hero.pos, ch.pos );
					//보스는 절반만 끌려오므로 두 배로
					if (d > 1) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, hero.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ), Char.hasProp( ch, Char.Property.BOSS ) ? 2 * (d - 1) - 1 : d - 1, false, false, PUSH );
					Buff.prolong( ch, Roots.class, 3f );
				}
				done( hero );
			}
		} );
	}

	//칼날 부채: 다섯 자루가 한꺼번에 펼쳐져 날아감
	private static void bladeFan( final Hero hero, int cell ){
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.WONT_STOP );
		final ConeAOE cone = new ConeAOE( b, MageSpell.BLADE_FAN.range, 80, Ballistica.STOP_SOLID );
		cone.cells.remove( hero.pos );
		PointF from = hero.sprite.center();
		float a = PointF.angle( from, MageFX.middle( cell ) );
		for (int i = -2; i <= 2; i++){
			PointF to = new PointF().polar( a + i * 0.32f, 62 );
			to.offset( from );
			MageFX.fly( FxSheet.T_BOLT, from, to, 330f, 0xD0DCEC, null );
		}
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.3f );
		MageFX.after( hero.sprite, 0.17f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.1f );
				for (Char ch : foesIn( cone.cells )){
					if (seen( ch.pos )) MageFX.play( FxSheet.T_HIT, ch.pos );
					if (hurt( hero, ch, MageSpell.BLADE_FAN, 1f )) Buff.affect( ch, Bleeding.class ).set( 4 + lvl( hero ) );
				}
				done( hero );
			}
		} );
	}

	private static void greatsword( final Hero hero, final int cell ){
		final PointF at = MageFX.floor( cell );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 0.8f );
		MageFX.fall( FxSheet.T_GREAT, at, 0.08f, 0.2f, 130, 0, 0.5f, new Callback() {
			@Override
			public void call(){
				new SheetFX( FxSheet.T_CRATER ).at( at ).lay();
				Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 1f, 0.7f );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 0.9f );
				PixelScene.shake( 5, 0.45f );
				for (Char ch : foesIn( area( cell, 1 ) )) if (hurt( hero, ch, MageSpell.GREATSWORD, ch.pos == cell ? 1f : 0.7f )) Buff.prolong( ch, Vulnerable.class, 5f );
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 폭풍학파

	//상승 기류: 적을 공중으로 띄웠다 떨어뜨림
	private static void updraft( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		new SheetFX( FxSheet.W_LIFT ).at( MageFX.floor( cell ) ).show();
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.7f );
		final boolean heavy = Char.hasProp( ch, Char.Property.IMMOVABLE );
		if (!heavy) ch.sprite.jump( cell, cell, 26, 0.55f, null );
		MageFX.after( hero.sprite, heavy ? 0.3f : 0.58f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 0.8f, 1f );
				CellEmitter.bottom( cell ).burst( EarthParticle.FACTORY, 6 );
				PixelScene.shake( 1, 0.2f );
				if (hurt( hero, ch, MageSpell.UPDRAFT, 1f )){
					if (heavy || boss( ch )) Buff.prolong( ch, Vertigo.class, 2f );
					else Buff.prolong( ch, Paralysis.class, 2f );
				}
				done( hero );
			}
		} );
	}

	//천 갈래 칼바람: 바람이 다섯 번, 저마다 그 안의 아무 적이나 벰
	private static void thousandCuts( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.2f );
		cut( hero, cells, cell, 0 );
	}

	private static final int CUTS = 5;

	private static void cut( final Hero hero, final ArrayList<Integer> cells, final int cell, final int n ){
		final ArrayList<Char> in = foesIn( cells );
		if (n >= CUTS){
			done( hero );
			return;
		}
		final Char ch = in.isEmpty() ? null : Random.element( in );
		PointF at = ch == null ? MageFX.middle( Random.element( cells ) ) : ch.sprite.center();
		new SheetFX( FxSheet.W_CUT ).at( at ).turn( Random.Float( 360 ) ).show();
		//적이 없는 자리에는 빈 바람만
		if (ch == null || in.size() > 1) new SheetFX( FxSheet.W_CUT ).at( MageFX.middle( Random.element( cells ) ) ).turn( Random.Float( 360 ) ).delay( 0.05f ).fade( 0.6f ).show();
		MageFX.after( hero.sprite, 0.1f, new Callback() {
			@Override
			public void call(){
				if (ch != null){
					Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.2f + 0.08f * n );
					hurt( hero, ch, MageSpell.THOUSAND_CUTS, 1f );
				}
				cut( hero, cells, cell, n + 1 );
			}
		} );
	}

	//Hero.defenseSkill: 바람 장막
	public static float evasionMult( Hero hero ){ return hero.buff( WindGuard.class ) == null ? 1f : WindGuard.EVASION; }

	// ─────────────────────────────── 성좌의 탑

	//별빛 포화: 떠 있는 별마다 가장 가까운 적에게 한 줄기씩
	private static void starVolley( final Hero hero ){
		final ArrayList<int[]> shots = new ArrayList<>();
		final ArrayList<Char> aim = new ArrayList<>();
		for (int star : Constellation.of( hero )){
			Char best = null;
			for (Char ch : visibleFoes( hero )){
				int d = Dungeon.level.distance( star, ch.pos );
				if (d > MageSpell.STAR_VOLLEY.range || ch.pos != star && new Ballistica( star, ch.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != ch.pos) continue;
				if (best == null || d < Dungeon.level.distance( star, best.pos )) best = ch;
			}
			if (best == null) continue;
			shots.add( new int[]{ star, best.pos } );
			aim.add( best );
		}
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 1.5f );
		if (shots.isEmpty()){
			done( hero );
			return;
		}
		final int[] left = { shots.size() };
		for (int i = 0; i < shots.size(); i++){
			final Char ch = aim.get( i );
			MageFX.fly( FxSheet.C_SHOT, MageFX.floor( shots.get( i )[0] ), ch.sprite.center(), 250f, School.STAR.color, new Callback() {
				@Override
				public void call(){
					MageFX.play( FxSheet.C_GLINT, ch.sprite.center() );
					Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.8f, 1.4f );
					hurt( hero, ch, MageSpell.STAR_VOLLEY, 1f );
					if (--left[0] <= 0) done( hero );
				}
			} );
		}
	}

	//오각성의 꼭짓점 (가운데에서 가로, 세로)
	private static final int[][] POINTS = { { 0, -2 }, { 2, -1 }, { 1, 2 }, { -1, 2 }, { -2, -1 } };

	private static void pentagram( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		new SheetFX( FxSheet.C_PENTA ).at( MageFX.floor( cell ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.5f );
		MageFX.after( hero.sprite, 0.42f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.6f );
				PixelScene.shake( 2, 0.3f );
				for (Char ch : foesIn( cells )){
					if (seen( ch.pos )) MageFX.play( FxSheet.C_GLINT, ch.sprite.center() );
					if (hurt( hero, ch, MageSpell.PENTAGRAM, 1f )) Buff.prolong( ch, Roots.class, 2f );
				}
				int w = Dungeon.level.width();
				for (int[] p : POINTS){
					int x = cell % w + p[0], y = cell / w + p[1], c = x + y * w;
					if (x > 0 && y > 0 && x < w - 1 && y < Dungeon.level.height() - 1 && cells.contains( c )) Constellation.raise( hero, c );
				}
				done( hero );
			}
		} );
	}

	//별의 무덤: 떠 있는 별을 모두 삼켜 무너지는 검은 구멍
	private static void blackHole( final Hero hero, final int cell ){
		final ArrayList<Integer> stars = Constellation.of( hero );
		for (int c : stars) if (c != cell) MageFX.fly( FxSheet.C_SHOT, MageFX.floor( c ), MageFX.floor( cell ), 150f, School.STAR.color, null );
		new SheetFX( FxSheet.C_HOLE ).at( MageFX.floor( cell ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.6f );
		final int swallowed = stars.size();
		MageFX.after( hero.sprite, 0.5f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.6f );
				ArrayList<Char> near = foesIn( area( cell, 3 ) );
				java.util.Collections.sort( near, new java.util.Comparator<Char>() {
					@Override
					public int compare( Char a, Char o ){ return Dungeon.level.distance( cell, a.pos ) - Dungeon.level.distance( cell, o.pos ); }
				} );
				for (Char ch : near) if (ch.pos != cell && !Char.hasProp( ch, Char.Property.IMMOVABLE )) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ), 3, false, false, PUSH );
				MageFX.after( hero.sprite, 0.46f, new Callback() {
					@Override
					public void call(){
						Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.8f );
						PixelScene.shake( 4, 0.5f );
						for (Char ch : foesIn( area( cell, 3 ) )) hurt( hero, ch, MageSpell.BLACK_HOLE, 1f + 0.15f * swallowed );
						Constellation.clear( hero );
						done( hero );
					}
				} );
			}
		} );
	}

	// ─────────────────────────────── 월식 결사

	//옮겨 갈 수 있는 해로운 효과
	private static final Class<?>[] SPREADS = { Weakness.class, Vulnerable.class, Hex.class, Cripple.class, Blindness.class, Chill.class, Roots.class, Slow.class, Vertigo.class };

	//저주 전염: 대상에게 걸린 해로운 효과를 2타일 안의 적에게 옮김. 걸린 것이 없으면 먼저 약화시킴
	private static void contagion( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		MageFX.play( FxSheet.D_HIT, ch.sprite.center() );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.9f, 1.1f );
		final ArrayList<Char> others = foesIn( area( cell, 2 ) );
		others.remove( ch );
		for (Char o : others) if (seen( o.pos )) MageFX.streak( FxSheet.D_SIPHON, o.sprite.center(), ch.sprite.center(), 6, 0.08f, 0.01f );
		MageFX.after( hero.sprite, 0.3f, new Callback() {
			@Override
			@SuppressWarnings( "unchecked" )
			public void call(){
				if (curses( ch ) == 0) Buff.prolong( ch, Weakness.class, 6f );
				for (Char o : others){
					for (Class<?> c : SPREADS){
						FlavourBuff b = ch.buff( (Class<? extends FlavourBuff>) c );
						if (b != null) Buff.prolong( o, (Class<? extends FlavourBuff>) c, Math.max( 3f, b.cooldown() ) );
					}
					if (ch.buff( Burning.class ) != null) burn( o );
					if (ch.buff( Poison.class ) != null) Buff.affect( o, Poison.class ).set( 5 );
					Bleeding blood = ch.buff( Bleeding.class );
					if (blood != null) Buff.affect( o, Bleeding.class ).set( blood.level() );
					if (seen( o.pos )) MageFX.play( FxSheet.D_HIT, o.sprite.center() );
				}
				Sample.INSTANCE.play( Assets.Sounds.DEBUFF );
				hurt( hero, ch, MageSpell.CONTAGION, 1f );
				for (Char o : others) hurt( hero, o, MageSpell.CONTAGION, 0.7f );
				done( hero );
			}
		} );
	}

	//영혼 수확: 앞을 크게 휩쓸어, 숨이 얼마 남지 않은 적은 그대로 거둠
	private static final float REAP = 0.2f, REAP_HEAL = 0.08f;

	private static void soulReap( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, MageSpell.SOUL_REAP.range, 130, FxSheet.D_REAP, FxSheet.D_REAP );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f );
		MageFX.after( hero.sprite, 0.16f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.7f );
				int souls = 0;
				for (Char ch : foesIn( cone.cells )){
					PointF at = ch.sprite.center();
					boolean alive = hurt( hero, ch, MageSpell.SOUL_REAP, 1f );
					if (alive && !boss( ch ) && ch.HP <= ch.HT * REAP){
						ch.sprite.showStatus( 0xBC6CF8, Messages.get( MageArts.class, "reaped" ) );
						MageCast.strike( ch, ch.HP + ch.shielding(), School.ECLIPSE );
						if (!ch.isAlive()){
							alive = false;
							MagusTalents.onSpellKill( hero, ch );
						}
					}
					if (!alive){
						souls++;
						MageFX.fly( FxSheet.D_SOUL, at, hero.sprite.center(), 190f, School.ECLIPSE.color, null );
					}
				}
				heal( hero, Math.round( hero.HT * REAP_HEAL * souls ) );
				done( hero );
			}
		} );
	}

	//긴 밤: 보이는 모든 적의 머리 위에 이지러진 달이 걸림
	private static void longNight( final Hero hero ){
		final ArrayList<Char> foes = visibleFoes( hero );
		int n = 0;
		for (Char ch : foes) new SheetFX( FxSheet.D_NIGHT ).on( ch.sprite, 0, -ch.sprite.bodyHeight() / 2 ).delay( 0.04f * (n++ % 5) ).show();
		GameScene.flash( 0x70100018, false );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 1f, 0.5f );
		MageFX.after( hero.sprite, 0.5f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.DEGRADE );
				for (Char ch : foes) if (foe( ch )){
					Buff.prolong( ch, Weakness.class, 6f );
					Buff.prolong( ch, Vulnerable.class, 6f );
					Buff.prolong( ch, Blindness.class, 6f );
					hurt( hero, ch, MageSpell.LONG_NIGHT, 1f );
				}
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 수류학파

	private static void bubble( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 1.5f );
		if (foe( ch )){
			Buff.detach( ch, Bubble.class );
			Buff.affect( ch, Bubble.class ).set( boss( ch ) ? 1 : Bubble.TURNS );
		}
		done( hero );
	}

	//물방울 감옥: 갇힌 동안 움직이지 못하고, 다치거나 때가 되면 터져 둘레까지 휩쓺
	public static class Bubble extends Buff {
		public static final int TURNS = 3;
		{ type = buffType.NEGATIVE; announced = true; }
		private int left = TURNS;
		private boolean popped = false;
		private SheetFX look;

		void set( int turns ){
			left = turns;
			postpone( 1f );
		}

		@Override
		public boolean attachTo( Char target ){
			if (!super.attachTo( target )) return false;
			target.paralysed++;
			return true;
		}

		@Override
		public void detach(){
			super.detach();
			if (target.paralysed > 0) target.paralysed--;
		}

		@Override
		public boolean act(){
			if (--left <= 0) pop();
			spend( TICK );
			return true;
		}

		//피해를 입은 순간 (Char.damage)
		public static void onDamaged( Char ch, int dmg ){
			if (dmg <= 0 || !(ch instanceof Mob)) return;
			Bubble b = ch.buff( Bubble.class );
			if (b != null) b.pop();
		}

		//그 피해가 다 들어간 다음 순간에 터짐
		private void pop(){
			if (popped) return;
			popped = true;
			final Char ch = target;
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act(){
					Actor.remove( this );
					int at = ch.pos;
					detach( ch );
					Hero hero = Dungeon.hero;
					if (hero == null || !hero.isAlive()) return true;
					if (seen( at )){
						MageFX.play( FxSheet.Q_POP, MageFX.middle( at ) );
						Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.9f );
						Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.5f, 1.8f );
					}
					ArrayList<Integer> cells = area( at, 1 );
					ArrayList<Char> hit = foesIn( cells );
					wet( cells );
					for (Char o : hit) hurt( hero, o, MageSpell.BUBBLE, o == ch ? 1f : 0.7f );
					return true;
				}
			} );
		}

		private static void detach( Char ch ){ Buff.detach( ch, Bubble.class ); }

		@Override public int icon(){ return BuffIndicator.PARALYSIS; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.35f, 0.85f, 1f ); }
		@Override public String name(){ return MageSpell.BUBBLE.title(); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( Dungeon.hero );
			return Messages.get( this, "desc", MageSpell.BUBBLE.min( l ), MageSpell.BUBBLE.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on){
				target.sprite.add( CharSprite.State.PARALYSED );
				if ((look == null || look.parent == null)) look = new SheetFX( FxSheet.Q_BUBBLE ).on( target.sprite, 0, 0 ).loop().show();
			} else {
				if (target.paralysed <= 1) target.sprite.remove( CharSprite.State.PARALYSED );
				if (look != null){ look.killAndErase(); look = null; }
			}
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}

	//물의 분신: 제자리에 서서 적의 눈길을 끌다, 쓰러지거나 때가 되면 터짐. 한 번에 하나
	public static class WaterClone extends NPC {
		public static final int TURNS = 10, LURE = 8;
		{
			spriteClass = WaterCloneSprite.class;
			alignment = Alignment.ALLY;
			state = PASSIVE;
			properties.add( Property.INORGANIC );
			immunities.add( AllyBuff.class );
			actPriority = MOB_PRIO + 1;
		}
		private int left = TURNS;
		private boolean burst = false;

		public static int health( int lvl ){ return 15 + 5 * lvl; }

		static void raise( Hero hero, int cell ){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof WaterClone) ((WaterClone) m).burst();
			WaterClone c = new WaterClone();
			c.HP = c.HT = health( lvl( hero ) );
			c.pos = cell;
			GameScene.add( c, 1f );
			wet( spot( cell ) );
			Dungeon.level.occupyCell( c );
			new SheetFX( FxSheet.Q_CLEANSE ).at( MageFX.middle( cell ) ).show();
			Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 1.1f );
			c.lure();
		}

		//둘레의 적이 이쪽을 노림 (보스는 속지 않음)
		private void lure(){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (!foe( m ) || boss( m ) || m.state == m.PASSIVE || Dungeon.level.distance( pos, m.pos ) > LURE) continue;
				if (m.pos != pos && new Ballistica( m.pos, pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != pos) continue;
				if (m.state == m.SLEEPING) continue;
				m.aggro( this );
			}
		}

		@Override
		protected boolean act(){
			if (left-- <= 0){
				burst();
				return true;
			}
			lure();
			return super.act();
		}

		//터지며 인접한 적을 밀어냄. 때리던 적의 차례가 끝난 다음 순간에
		private void burst(){
			if (burst) return;
			burst = true;
			final int at = pos;
			destroy();
			if (sprite != null) sprite.die();
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act(){
					Actor.remove( this );
					Hero hero = Dungeon.hero;
					if (hero == null || !hero.isAlive()) return true;
					if (seen( at )){
						MageFX.play( FxSheet.Q_POP, MageFX.middle( at ) );
						MageFX.play( FxSheet.Q_HIT, MageFX.middle( at ) );
						Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.7f );
					}
					ArrayList<Integer> cells = area( at, 1 );
					ArrayList<Char> hit = foesIn( cells );
					wet( cells );
					for (Char o : hit) if (hurt( hero, o, MageSpell.WATER_CLONE, 1f )) push( o, at, 1 );
					return true;
				}
			} );
		}

		@Override public void die( Object cause ){ burst(); }
		@Override public int defenseSkill( Char enemy ){ return 0; }
		@Override public String description(){ return Messages.get( this, "desc", Math.max( 0, left ) ); }
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); state = PASSIVE; }
	}

	//수룡: 고른 적부터 가까운 적으로 옮겨 가며 다섯까지 꿰뚫고 시전자에게 돌아옴
	private static final int DRAGON_FOES = 5, DRAGON_LEAP = 6;
	public static int dragonShield( int lvl ){ return 3 + lvl / 2; }

	private static void waterDragon( final Hero hero, int cell ){
		final ArrayList<Char> foes = new ArrayList<>();
		Char now = Actor.findChar( cell );
		while (now != null && foes.size() < DRAGON_FOES){
			foes.add( now );
			Char best = null;
			for (Char o : visibleFoes( hero )){
				int d = Dungeon.level.distance( now.pos, o.pos );
				if (foes.contains( o ) || d > DRAGON_LEAP || new Ballistica( now.pos, o.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != o.pos) continue;
				if (best == null || d < Dungeon.level.distance( now.pos, best.pos )) best = o;
			}
			now = best;
		}
		if (foes.isEmpty()){ done( hero ); return; }
		ArrayList<PointF> way = new ArrayList<>();
		way.add( hero.sprite.center() );
		for (Char ch : foes) way.add( ch.sprite.center() );
		way.add( hero.sprite.center() );
		Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.5f );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.5f, 1.4f );
		MageFX.Serpent.go( way, new MageFX.Serpent.Pass() {
			@Override
			public void at( int n ){
				Char ch = foes.get( n );
				if (!foe( ch )) return;
				MageFX.play( FxSheet.Q_HIT, ch.sprite.center() );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 0.8f );
				Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.9f );
				PixelScene.shake( 1, 0.2f );
				wet( spot( ch.pos ) );
				hurt( hero, ch, MageSpell.WATER_DRAGON, n == 0 ? 1f : 0.8f );
			}
		}, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.Q_HIT, hero.sprite.center() );
				shield( hero, foes.size() * dragonShield( lvl( hero ) ) );
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 몸에 두르는 마법

	private static <T extends Aura> void aura( Hero hero, Class<T> c ){ Buff.affect( hero, c ).set(); }

	//몇 턴 동안 이어지며 턴마다 무언가를 함. 둘레의 그림은 look
	public static abstract class Aura extends Buff {
		{ type = buffType.POSITIVE; announced = true; }
		protected int left = 0;
		private SheetFX look;

		protected abstract int turns();
		protected abstract MageSpell spell();
		protected FxSheet look(){ return null; }
		protected void tick( Hero hero ){}

		void set(){
			left = turns();
			//쓴 턴은 세지 않음
			postpone( 1f );
		}

		@Override
		public boolean act(){
			tick( (Hero) target );
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public String name(){ return spell().title(); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (turns() - left) / (float) turns() ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return spell().damaging() ? Messages.get( this, "desc", left, spell().min( l ), spell().max( l ) ) : Messages.get( this, "desc", left );
		}
		@Override public void fx( boolean on ){
			if (look() == null) return;
			if (on && (look == null || look.parent == null)) look = new SheetFX( look() ).on( target.sprite, 0, 0 ).loop().fade( 0.85f ).show();
			else if (!on && look != null){ look.killAndErase(); look = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}

	//불꽃 망토: 불에 타지 않으며, 인접한 적을 태움
	public static class FlameCloak extends Aura {
		{ immunities.add( Burning.class ); }
		@Override protected int turns(){ return 10; }
		@Override protected MageSpell spell(){ return MageSpell.FLAME_CLOAK; }
		@Override protected FxSheet look(){ return FxSheet.F_CLOAK; }
		@Override protected void tick( Hero hero ){
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( hero.pos + n );
				if (!foe( ch )) continue;
				if (seen( ch.pos )) CellEmitter.get( ch.pos ).burst( FlameParticle.FACTORY, 4 );
				if (hurt( hero, ch, MageSpell.FLAME_CLOAK, 1f )) burn( ch );
			}
		}
		@Override public int icon(){ return BuffIndicator.FIRE; }
	}

	//서리 갑옷: 근접 공격을 해 온 적에게 한기
	public static class FrostArmor extends Aura {
		@Override protected int turns(){ return 10; }
		@Override protected MageSpell spell(){ return MageSpell.FROST_ARMOR; }
		private MageFX.Orbit shards;
		@Override public void fx( boolean on ){
			if (on && (shards == null || shards.parent == null)) shards = MageFX.Orbit.on( target.sprite, FxSheet.I_ORB, 4, 13, 5, -2, 2.2f, false );
			else if (!on && shards != null){ shards.killAndErase(); shards = null; }
		}
		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.5f, 0.85f, 1f ); }
	}

	static void onHeroDefended( Hero hero, Char enemy ){
		if (hero.buff( FrostArmor.class ) == null || !foe( enemy ) || !Dungeon.level.adjacent( hero.pos, enemy.pos )) return;
		if (enemy.sprite != null && seen( enemy.pos )) MageFX.play( FxSheet.I_HIT, enemy.sprite.center() );
		chill( enemy, 4f );
	}

	public static class Overcharge extends Aura {
		@Override protected int turns(){ return 8; }
		@Override protected MageSpell spell(){ return MageSpell.OVERCHARGE; }
		@Override protected FxSheet look(){ return FxSheet.S_AURA; }
		@Override public int icon(){ return BuffIndicator.RECHARGING; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.9f, 0.3f ); }
	}

	//검의 폭풍: 2타일 안의 모든 적을 벰
	public static class BladeStorm extends Aura {
		@Override protected int turns(){ return 8; }
		@Override protected MageSpell spell(){ return MageSpell.BLADE_STORM; }
		@Override protected void tick( Hero hero ){
			ArrayList<Char> hit = foesIn( area( hero.pos, MageSpell.BLADE_STORM.range ) );
			if (hit.isEmpty()) return;
			new SheetFX( FxSheet.T_STORM ).on( hero.sprite, 0, 0 ).show();
			Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.1f );
			for (Char ch : hit) hurt( hero, ch, MageSpell.BLADE_STORM, 1f );
		}
		private MageFX.Orbit blades;
		@Override public void fx( boolean on ){
			if (on && (blades == null || blades.parent == null)) blades = MageFX.Orbit.on( target.sprite, FxSheet.T_ORBIT, 6, 30, 20, 0, 4.4f, true );
			else if (!on && blades != null){ blades.killAndErase(); blades = null; }
		}
		@Override public int icon(){ return BuffIndicator.WEAPON; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.7f, 0.8f, 1f ); }
	}

	public static class WindGuard extends Aura {
		public static final float EVASION = 1.75f;
		@Override protected int turns(){ return 8; }
		@Override protected MageSpell spell(){ return MageSpell.WIND_GUARD; }
		@Override protected FxSheet look(){ return FxSheet.W_WARD; }
		@Override public int icon(){ return BuffIndicator.DUEL_EVASIVE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.6f, 1f, 0.85f ); }
	}

	//폭풍의 눈: 매 턴 3타일 안의 적을 때리고 바깥으로 밀어냄
	public static class StormEye extends Aura {
		@Override protected int turns(){ return 6; }
		@Override protected MageSpell spell(){ return MageSpell.STORM_EYE; }
		@Override protected FxSheet look(){ return FxSheet.W_WARD; }
		@Override protected void tick( Hero hero ){
			ArrayList<Char> hit = farFirst( hero, foesIn( area( hero.pos, MageSpell.STORM_EYE.range ) ) );
			if (hit.isEmpty()) return;
			new SheetFX( FxSheet.W_EYE ).at( MageFX.floor( hero.pos ) ).pace( 1.5f ).lay();
			Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f );
			for (Char ch : hit) if (hurt( hero, ch, MageSpell.STORM_EYE, 1f )) push( ch, hero.pos, Char.hasProp( ch, Char.Property.BOSS ) ? 0 : 1 );
		}
		@Override public int icon(){ return BuffIndicator.LEVITATION; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.5f, 1f, 0.85f ); }
	}

	// ─────────────────────────────── 바닥에 펼치는 마법 (모래 늪·성운·뇌운·소용돌이)

	private static void zone( Hero hero, MageSpell s, int cell ){
		//뇌운은 겹쳐 부를 수 없음: 새로 부르면 먼저 있던 것이 걷힘 (12-27 — 겹치면 매 턴 피해가 끝없이 쌓였음)
		if (s == MageSpell.THUNDERCLOUD) for (Zone z : hero.buffs( Zone.class )) if (z.spell == s) z.detach();
		Buff.append( hero, Zone.class ).set( s, cell );
	}

	public static class Zone extends Buff {
		public static final int RADIUS = 2;
		{ type = buffType.POSITIVE; }

		private MageSpell spell = MageSpell.QUICKSAND;
		private int cell, left, depth, branch;
		private MageFX.Patch look;

		public static int turns( MageSpell s ){ return s == MageSpell.QUICKSAND ? 8 : s == MageSpell.NEBULA ? 6 : 5; }

		void set( MageSpell s, int cell ){
			spell = s;
			this.cell = cell;
			left = turns( s );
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
			ArrayList<Char> in = foesIn( area( cell, RADIUS ) );
			if (spell == MageSpell.THUNDERCLOUD){
				//뇌운: 매 턴 벼락 두 줄기가 서로 다른 적에게
				for (int i = 0; i < 2 && !in.isEmpty(); i++){
					Char ch = in.remove( Random.Int( in.size() ) );
					if (seen( ch.pos )){
						new SheetFX( FxSheet.S_STRIKE ).at( MageFX.floor( ch.pos ) ).delay( 0.1f * i ).show();
						Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 1.1f + 0.2f * i );
					}
					hurt( hero, ch, spell, 1f );
				}
			} else if (spell == MageSpell.MAELSTROM){
				//소용돌이: 가운데에 가까운 적부터 한 타일씩 끌려 들어감
				if (seen( cell )) Sample.INSTANCE.play( Assets.Sounds.WATER, 0.7f, 0.6f );
				ArrayList<Char> near = foesIn( area( cell, RADIUS + 1 ) );
				java.util.Collections.sort( near, new java.util.Comparator<Char>() {
					@Override
					public int compare( Char a, Char o ){ return Dungeon.level.distance( cell, a.pos ) - Dungeon.level.distance( cell, o.pos ); }
				} );
				for (Char ch : near){
					if (in.contains( ch ) && !hurt( hero, ch, spell, 1f )) continue;
					if (ch.pos != cell && !Char.hasProp( ch, Char.Property.IMMOVABLE )) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ), 1, false, false, PUSH );
				}
			} else for (Char ch : in){
				if (spell == MageSpell.QUICKSAND && ch.flying) continue;
				if (!hurt( hero, ch, spell, 1f )) continue;
				if (spell == MageSpell.QUICKSAND) Buff.prolong( ch, Slow.class, 2f );
				else Buff.prolong( ch, Blindness.class, 2f );
			}
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public String name(){ return spell.title(); }
		@Override public int icon(){ return spell == MageSpell.THUNDERCLOUD ? BuffIndicator.STORM_ORB : spell == MageSpell.NEBULA ? BuffIndicator.STARS : spell == MageSpell.MAELSTROM ? BuffIndicator.VERTIGO : BuffIndicator.ROOTS; }
		@Override public void tintIcon( Image icon ){
			if (spell == MageSpell.THUNDERCLOUD) icon.hardlight( 0.65f, 0.7f, 0.9f );
			else if (spell == MageSpell.NEBULA) icon.hardlight( 0.55f, 0.6f, 1f );
			else if (spell == MageSpell.MAELSTROM) icon.hardlight( 0.35f, 0.85f, 1f );
			else icon.hardlight( 0.95f, 0.8f, 0.45f );
		}
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (turns( spell ) - left) / (float) turns( spell ) ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, spell.name().toLowerCase( java.util.Locale.ENGLISH ), left, spell.min( l ), spell.max( l ) );
		}
		@Override public void fx( boolean on ){
			if (on && (look == null || look.parent == null) && here()){
				if (spell == MageSpell.THUNDERCLOUD) look = MageFX.Patch.over( FxSheet.S_CLOUD, cell, 22, 0.86f );
				else if (spell == MageSpell.MAELSTROM) look = MageFX.Patch.lay( FxSheet.Q_POOL, cell, 0.9f );
				else look = MageFX.Patch.lay( spell == MageSpell.NEBULA ? FxSheet.C_NEBULA : FxSheet.E_SAND, cell, spell == MageSpell.NEBULA ? 1f : 0.88f );
			} else if (!on && look != null){ look.end(); look = null; }
		}
		private static final String SPELL = "spell", CELL = "cell", LEFT = "left", DEPTH = "depth", BRANCH = "branch";
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( SPELL, spell.name() ); b.put( CELL, cell ); b.put( LEFT, left ); b.put( DEPTH, depth ); b.put( BRANCH, branch ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); spell = MageSpell.load( b.getString( SPELL ) ); cell = b.getInt( CELL ); left = b.getInt( LEFT ); depth = b.getInt( DEPTH ); branch = b.getInt( BRANCH ); }
	}
}
