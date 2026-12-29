/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 배틀메이지 (12-29, 사용자 요청): 마도서에 마력 칼날을 세우고 붙어서 싸움. 마법을 시전하면 다음 근접 공격에 마력이 실리고, 때릴 때마다 마나를 되찾음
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

import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;

import static com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.*;

public class MageBattle {

	private static boolean boss( Char ch ){ return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ); }
	public static boolean is( Hero hero ){ return School.of( hero ) == School.BATTLE; }

	// ── 고유 효과: 마도서의 마력 칼날 (ArcaneTome.min·max), 실린 마력, 마나 회수
	public static int tomeMin( int lvl ){ return 3 + lvl; }
	public static int tomeMax( int lvl ){ return 16 + 4 * lvl; }

	//근접 공격이 적중할 때마다 되찾는 마나
	public static final float REGAIN = 3f;

	//실린 마력: 소모한 마나가 클수록 강함
	public static class Charge extends Buff {
		public static final int TURNS = 8;
		{ type = buffType.POSITIVE; }
		private float weight = 0;
		private int left = 0;
		private MageFX.Orbit look;

		static void load( Hero hero, MageSpell s ){
			Charge c = Buff.affect( hero, Charge.class );
			c.weight = Math.max( c.weight, s.baseCost / 10f );
			c.left = TURNS;
			BuffIndicator.refreshHero();
		}

		int min( Hero hero ){ return Math.max( 1, Math.round( (2 + 0.6f * lvl( hero )) * weight * MagusTalents.schoolMult( hero ) * bareMult( hero ) ) ); }
		int max( Hero hero ){ return Math.max( min( hero ), Math.round( (5 + 1.4f * lvl( hero )) * weight * MagusTalents.schoolMult( hero ) * bareMult( hero ) ) ); }

		@Override
		public boolean act(){
			if (--left <= 0 || !is( (Hero) target )) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.MANA_CHARGE; }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){ return Messages.get( this, "desc", min( (Hero) target ), max( (Hero) target ), left ); }
		@Override public void fx( boolean on ){
			if (on && (look == null || look.parent == null)) look = MageFX.Orbit.on( target.sprite, FxSheet.B_MOTE, 2, 11, 4, 1, 4.2f, false );
			else if (!on && look != null){ look.killAndErase(); look = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "weight", weight ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); weight = b.getFloat( "weight" ); left = b.getInt( "left" ); }
	}

	//MageCast.done: 마법이 끝난 뒤에 실림 (그 마법이 스스로 써 버리지 않게)
	private static MageSpell pending;
	static void onCast( Hero hero, MageSpell s ){ pending = is( hero ) ? s : null; }
	static void onDone( Hero hero ){
		if (pending == null || !is( hero )) return;
		Charge.load( hero, pending );
		pending = null;
	}

	//Hero.attackProc: 근접 공격이 적중함
	public static void onHeroHit( Hero hero, Char enemy, KindOfWeapon wep ){
		if (!is( hero ) || enemy == null || !foe( enemy ) || wep != null && !(wep instanceof MeleeWeapon)) return;
		boolean tome = wep instanceof ArcaneTome;
		if (tome && enemy.sprite != null && hero.sprite != null && hero.sprite.parent != null)
			new SheetFX( FxSheet.B_CUT ).at( enemy.sprite.center() ).turn( SheetFX.angle( hero.sprite.center(), enemy.sprite.center() ) ).fade( 0.8f ).show();
		regain( hero, REGAIN * MagusTalents.schoolMult( hero ) * (hero.buff( Trance.class ) != null ? 2f : 1f) );
		Charge c = hero.buff( Charge.class );
		if (c == null) return;
		int dmg = Hero.heroDamageIntRange( c.min( hero ), c.max( hero ) );
		c.detach();
		if (enemy.sprite != null) MageFX.play( FxSheet.B_BURST, enemy.sprite.center() );
		Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 1.1f );
		strike( enemy, dmg, School.BATTLE );
		if (!enemy.isAlive()) MagusTalents.onSpellKill( hero, enemy );
	}

	private static void regain( Hero hero, float amount ){
		Mana m = Mana.of( hero );
		if (m != null) m.gain( amount );
		if (hero.sprite != null && hero.sprite.parent != null) MageFX.motes( hero.sprite, 2, School.BATTLE.color );
	}

	//Hero.attackDelay
	public static float attackSpeed( Hero hero ){ return hero.buff( Trance.class ) != null ? Trance.SPEED : 1f; }

	//쓸 수 없으면 까닭 (MageCast.blocked)
	static String blocked( Hero hero, MageSpell s ){
		return (s == MageSpell.FLASH_DASH || s == MageSpell.METEOR_DIVE) && hero.rooted ? "rooted" : null;
	}

	//전광 돌진이 멈춰 설 자리: 대상까지의 곧은 길에서 대상 바로 앞. 길이 막혔으면 -1
	static int landing( Hero hero, int cell ){
		if (Dungeon.level.adjacent( hero.pos, cell )) return hero.pos;
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
		if (b.collisionPos != cell || b.dist < 2) return -1;
		int at = b.path.get( b.dist - 1 );
		for (int i = 1; i < b.dist; i++) if (Actor.findChar( b.path.get( i ) ) != null) return -1;
		return Dungeon.level.passable[at] && !Dungeon.level.avoid[at] ? at : -1;
	}

	static void cast( Hero hero, MageSpell s, int cell ){
		switch (s){
			case MANA_STRIKE:   smite( hero, cell ); break;
			case FLASH_DASH:    dash( hero, cell ); break;
			case BATTLE_TRANCE: Buff.affect( hero, Trance.class ).set(); body( hero, FxSheet.B_TRANCE ); Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.9f, 1.2f ); done( hero ); break;
			case ARCANE_WHIRL:  whirl( hero ); break;
			case RISING_BLOW:   rise( hero, cell ); break;
			case MANA_MAIL:     Buff.affect( hero, Mail.class ).set(); body( hero, FxSheet.B_GUARD ); Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.9f, 0.9f ); done( hero ); break;
			case METEOR_DIVE:   dive( hero, cell ); break;
			case MANA_FLURRY:   flurry( hero, Actor.findChar( cell ), cell, 0 ); break;
			default:            done( hero );
		}
	}

	//붙어서 쓰는 마법은 손을 뻗는 대신 휘두름
	static boolean swings( MageSpell s ){ return s == MageSpell.MANA_STRIKE || s == MageSpell.FLASH_DASH || s == MageSpell.RISING_BLOW || s == MageSpell.MANA_FLURRY || s == MageSpell.METEOR_DIVE; }

	private static float face( Hero hero, PointF to ){ return SheetFX.angle( hero.sprite.center(), to ); }

	// ── 마력 강타: 취약 3턴
	private static void smite( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		final PointF to = ch.sprite.center();
		MageFX.after( hero.sprite, 0.1f, new Callback() {
			@Override
			public void call(){
				new SheetFX( FxSheet.B_STRIKE ).at( to ).turn( face( hero, to ) ).show();
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
				PixelScene.shake( 1, 0.2f );
				if (hurt( hero, ch, MageSpell.MANA_STRIKE, 1f )) Buff.prolong( ch, Vulnerable.class, 3f );
				done( hero );
			}
		} );
	}

	// ── 전광 돌진: 대상의 앞까지 내달려 벰
	private static void dash( final Hero hero, final int cell ){
		final int to = landing( hero, cell ), from = hero.pos;
		final Char ch = Actor.findChar( cell );
		if (to == -1 || ch == null){ done( hero ); return; }
		final Callback cut = new Callback() {
			@Override
			public void call(){
				if (to != from){
					hero.move( to, false );
					Dungeon.level.occupyCell( hero );
					Dungeon.observe();
					GameScene.updateFog();
				}
				if (ch.isAlive() && ch.sprite != null){
					new SheetFX( FxSheet.B_CUT ).at( ch.sprite.center() ).turn( face( hero, ch.sprite.center() ) ).show();
					Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.1f );
					hurt( hero, ch, MageSpell.FLASH_DASH, 1f );
				}
				done( hero );
			}
		};
		if (to == from){ cut.call(); return; }
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.9f );
		PointF a = MageFX.floor( from ), b = MageFX.floor( to );
		a.y -= 4;
		b.y -= 4;
		MageFX.streak( FxSheet.B_TRAIL, a, b, 6, 0.02f, 0.006f );
		hero.sprite.jump( from, to, 0, 0.05f + 0.03f * Dungeon.level.distance( from, to ), cut );
	}

	// ── 전투 몰입: 근접 공격이 빨라지고, 되찾는 마나가 두 배
	public static class Trance extends MageArts.Aura {
		public static final float SPEED = 1.5f;
		@Override protected int turns(){ return 8; }
		@Override protected MageSpell spell(){ return MageSpell.BATTLE_TRANCE; }
		private SheetFX flow;
		@Override public void fx( boolean on ){
			if (on && (flow == null || flow.parent == null)) flow = new SheetFX( FxSheet.B_AURA ).on( target.sprite, 0, 0 ).loop().show();
			else if (!on && flow != null){ flow.killAndErase(); flow = null; }
		}
		@Override public int icon(){ return BuffIndicator.FURY; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.55f, 0.75f ); }
	}

	// ── 대회전: 적중한 적마다 마나를 되찾음
	public static final int WHIRL_MANA = 3, WHIRL_CAP = 12;
	private static void whirl( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.ARCANE_WHIRL.range );
		body( hero, FxSheet.B_WHIRL );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f );
		MageFX.after( hero.sprite, 0.16f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.8f );
				PixelScene.shake( 2, 0.3f );
				ArrayList<Char> hit = foesIn( cells );
				for (Char ch : hit) hurt( hero, ch, MageSpell.ARCANE_WHIRL, 1f );
				if (!hit.isEmpty()) regain( hero, Math.min( WHIRL_CAP, WHIRL_MANA * hit.size() ) );
				done( hero );
			}
		} );
	}

	// ── 승천격: 띄워 올려 기절시킴
	private static void rise( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		final boolean heavy = Char.hasProp( ch, Char.Property.IMMOVABLE );
		MageFX.after( hero.sprite, 0.1f, new Callback() {
			@Override
			public void call(){
				new SheetFX( FxSheet.B_RISE ).at( MageFX.floor( cell ) ).show();
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.4f );
				if (!heavy && ch.isAlive()) ch.sprite.jump( cell, cell, 18, 0.4f, null );
				MageFX.after( hero.sprite, heavy ? 0.1f : 0.42f, new Callback() {
					@Override
					public void call(){
						PixelScene.shake( 1, 0.2f );
						if (hurt( hero, ch, MageSpell.RISING_BLOW, 1f )){
							if (heavy || boss( ch )) Buff.prolong( ch, Daze.class, 3f );
							else Buff.prolong( ch, Paralysis.class, 2f );
						}
						done( hero );
					}
				} );
			}
		} );
	}

	// ── 마력 갑주: 받는 피해를 줄이고, 피해를 입을 때마다 마나를 되찾음
	public static class Mail extends MageArts.Aura {
		public static final float REDUCTION = 0.25f;
		public static final int MANA = 3;
		@Override protected int turns(){ return 10; }
		@Override protected MageSpell spell(){ return MageSpell.MANA_MAIL; }
		private MageFX.Orbit plates;
		@Override public void fx( boolean on ){
			if (on && (plates == null || plates.parent == null)) plates = MageFX.Orbit.on( target.sprite, FxSheet.B_PLATE, 3, 13, 5, 0, 1.8f, false );
			else if (!on && plates != null){ plates.killAndErase(); plates = null; }
		}
		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.6f, 0.75f ); }
	}

	//MageCast.reduceDamage
	static int reduceDamage( Hero hero, int dmg ){
		if (dmg <= 0 || hero.buff( Mail.class ) == null) return dmg;
		regain( hero, Mail.MANA );
		return Math.max( 1, Math.round( dmg * (1f - Mail.REDUCTION) ) );
	}

	// ── 유성 강하: 뛰어올라 내리꽂음
	private static void dive( final Hero hero, final int cell ){
		final int from = hero.pos;
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.7f );
		hero.sprite.jump( from, cell, 28, 0.36f, new Callback() {
			@Override
			public void call(){
				//뛰는 동안 누가 그 자리를 차지했으면 제자리로
				if (Actor.findChar( cell ) == null) hero.move( cell, false );
				else hero.sprite.place( hero.pos );
				Dungeon.level.occupyCell( hero );
				Dungeon.observe();
				GameScene.updateFog();
				new SheetFX( FxSheet.B_SLAM ).at( MageFX.floor( hero.pos ) ).lay();
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.9f );
				PixelScene.shake( 3, 0.4f );
				for (Char ch : MageArts.farFirst( hero, foesIn( area( hero.pos, 2 ) ) )){
					boolean near = Dungeon.level.adjacent( hero.pos, ch.pos );
					if (hurt( hero, ch, MageSpell.METEOR_DIVE, near ? 1f : 0.7f )) Buff.prolong( ch, Cripple.class, 3f );
				}
				done( hero );
			}
		} );
	}

	// ── 마력 난무: 여섯 번 몰아치고, 마지막 한 대는 둘레까지
	public static final int BLOWS = 6;
	public static final float FINISH = 1.6f;
	private static final FxSheet[] JAB = { FxSheet.B_JAB0, FxSheet.B_JAB1, FxSheet.B_JAB2 };
	private static void flurry( final Hero hero, final Char ch, final int cell, final int n ){
		if (ch == null || !ch.isAlive() || n >= BLOWS || !Dungeon.level.adjacent( hero.pos, ch.pos )){
			done( hero );
			return;
		}
		final boolean last = n == BLOWS - 1;
		MageFX.after( hero.sprite, last ? 0.16f : 0.09f, new Callback() {
			@Override
			public void call(){
				PointF at = ch.sprite.center();
				if (last){
					new SheetFX( FxSheet.B_STRIKE ).at( at ).turn( face( hero, at ) ).show();
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.9f );
					PixelScene.shake( 3, 0.3f );
					for (Char o : foesIn( area( ch.pos, 1 ) )) hurt( hero, o, MageSpell.MANA_FLURRY, o == ch ? FINISH : 1f );
				} else {
					at.offset( Random.Float( -4, 4 ), Random.Float( -4, 4 ) );
					MageFX.play( JAB[n % 3], at );
					Sample.INSTANCE.play( Assets.Sounds.HIT, 0.9f, 1f + 0.08f * n );
					hurt( hero, ch, MageSpell.MANA_FLURRY, 1f );
				}
				regain( hero, 1f );
				if (!last && hero.sprite != null && ch.isAlive()) hero.sprite.swing( cell );
				flurry( hero, ch, cell, n + 1 );
			}
		} );
	}
}
