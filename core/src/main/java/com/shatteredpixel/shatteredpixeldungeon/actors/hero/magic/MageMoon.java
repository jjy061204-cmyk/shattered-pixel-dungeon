/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 월광학파 (12-29, 사용자 요청): 마법을 시전할 때마다 달이 차고 이지러지며, 달의 모양에 따라 다음 마법이 달라짐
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
import com.watabou.utils.PointF;

import java.util.ArrayList;

import static com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.*;

public class MageMoon {

	//달의 위상: 초승달 마나 -25% · 상현달 사거리와 범위 +1 · 보름달 피해 +40% · 그믐달 시전한 뒤 투명화 2턴 (학파의 극의로 1·3·4번째가 커짐)
	public static final int NEW = 0, HALF = 1, FULL = 2, DARK = 3;
	public static final float SAVE = 0.25f, POWER = 0.40f, SLEEP_MULT = 1.5f;
	public static final int VEIL = 2;

	private static final FxSheet[] LOOK = { FxSheet.M_PH0, FxSheet.M_PH1, FxSheet.M_PH2, FxSheet.M_PH3 };

	//대마법사에게는 달의 위상이 없고, 만월을 시전하면 정해진 횟수만큼만 보름달이 뜸 (12-29)
	private static boolean grand( Hero hero ){ return School.of( hero ) == School.GRAND; }

	//달의 위상 (월광학파인 동안 언제나 붙어 있음)
	public static class Phase extends Buff {
		{
			type = buffType.POSITIVE;
			revivePersists = true;
		}
		private int phase = NEW, hold = 0;
		//방금 시전한 마법과 그때의 달
		private MageSpell cast;
		private int castAt = -1;
		private boolean veil = false;

		public int moon(){ return hold > 0 ? FULL : phase; }
		public int held(){ return hold; }

		@Override
		public boolean act(){
			if (School.of( (Hero) target ) != School.MOON && !(grand( (Hero) target ) && hold > 0)) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.MOON_PHASE + moon(); }
		@Override public String iconTextDisplay(){ return hold > 0 ? Integer.toString( hold ) : ""; }
		@Override public String name(){ return Messages.get( this, "name_" + moon() ); }
		@Override public String desc(){
			float m = MagusTalents.schoolMult( (Hero) target );
			int[] v = { Math.round( 100 * Math.min( 0.5f, SAVE * m ) ), 1, Math.round( 100 * POWER * m ), Math.round( VEIL * m ) };
			return Messages.get( this, "desc_" + moon(), v[moon()] ) + (hold > 0 ? "\n\n" + Messages.get( this, "held", hold ) : "\n\n" + Messages.get( this, "next", Messages.get( this, "name_" + (moon() + 1) % 4 ) ));
		}
		private static final String PHASE = "phase", HOLD = "hold";
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( PHASE, phase ); b.put( HOLD, hold ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); phase = b.getInt( PHASE ); hold = b.getInt( HOLD ); }
	}

	public static Phase of( Hero hero ){
		if (School.of( hero ) != School.MOON) return grand( hero ) ? hero.buff( Phase.class ) : null;
		Phase p = hero.buff( Phase.class );
		return p != null ? p : Buff.affect( hero, Phase.class );
	}

	//지금 떠 있는 달 (월광학파가 아니면 -1)
	public static int now( Hero hero ){
		Phase p = hero == null ? null : hero.buff( Phase.class );
		if (School.of( hero ) != School.MOON) return grand( hero ) && p != null && p.hold > 0 ? FULL : -1;
		return p == null ? NEW : p.moon();
	}

	public static float costMult( Hero hero ){ return now( hero ) == NEW ? 1f - Math.min( 0.5f, SAVE * MagusTalents.schoolMult( hero ) ) : 1f; }

	//겨눌 때의 사거리
	public static int extraRange( Hero hero ){ return now( hero ) == HALF ? 1 : 0; }

	//방금 시전한 마법의 범위에 더할 타일
	private static int wide( Hero hero, MageSpell s ){
		Phase p = hero.buff( Phase.class );
		return p != null && p.cast == s && p.castAt == HALF ? 1 : 0;
	}

	static float damageMult( Hero hero, MageSpell s ){
		Phase p = School.of( hero ) == School.MOON || grand( hero ) ? hero.buff( Phase.class ) : null;
		return p != null && p.cast == s && p.castAt == FULL ? 1f + POWER * MagusTalents.schoolMult( hero ) : 1f;
	}

	//MageCast.begin: 달이 한 번 넘어감
	static void onCast( Hero hero, MageSpell s ){
		boolean grand = grand( hero );
		Phase p = grand && s == MageSpell.FULL_MOON ? Buff.affect( hero, Phase.class ) : of( hero );
		if (p == null) return;
		p.cast = s;
		p.castAt = grand && p.hold <= 0 ? -1 : p.moon();
		p.veil = p.castAt == DARK;
		if (s == MageSpell.FULL_MOON){
			p.hold = HOLD_SPELLS;
			p.phase = DARK;
		} else if (p.hold > 0) p.hold--;
		else p.phase = (p.phase + 1) % 4;
		if (hero.sprite != null && hero.sprite.parent != null && s != MageSpell.FULL_MOON && !(grand && p.castAt == -1)) new SheetFX( LOOK[grand ? FULL : p.moon()] ).on( hero.sprite, 0, -hero.sprite.bodyHeight() / 2 - 10 ).show();
		BuffIndicator.refreshHero();
	}

	//MageCast.done: 그믐달에 시전했으면 어둠 속으로
	static void onDone( Hero hero ){
		Phase p = hero.buff( Phase.class );
		if (p == null || !p.veil) return;
		p.veil = false;
		Buff.prolong( hero, Invisibility.class, 1f + VEIL * MagusTalents.schoolMult( hero ) );
		Sample.INSTANCE.play( Assets.Sounds.MELD, 0.6f, 1.3f );
	}

	private static boolean boss( Char ch ){ return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ); }
	private static boolean seen( int cell ){ return Dungeon.level.heroFOV[cell]; }

	static void cast( Hero hero, MageSpell s, int cell ){
		switch (s){
			case MOON_BLADE:    blade( hero, cell ); break;
			case MOON_HALO:     halo( hero ); break;
			case LULLABY:       lullaby( hero, cell ); break;
			case MOONFALL:      moonfall( hero, cell ); break;
			case SILVER_MIRROR: Buff.affect( hero, Mirrors.class ).set(); Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.5f, 1.8f ); done( hero ); break;
			case FULL_MOON:     body( hero, FxSheet.M_FULL ); Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 0.8f ); done( hero ); break;
			case TWIN_MOON:     twin( hero, cell ); break;
			case MOON_SONATA:   Buff.affect( hero, Sonata.class ).set(); Sample.INSTANCE.play( Assets.Sounds.LULLABY, 0.7f, 1.2f ); done( hero ); break;
			default:            done( hero );
		}
	}

	//만월: 이만큼의 마법 동안 달이 보름달로 머무름
	public static final int HOLD_SPELLS = 3;

	// ── 초승달 칼날: 줄 위의 적을 모두 베고, 되돌아오며 절반의 피해로 한 번 더
	private static final float SPEED = 270f, BACK = 0.5f;
	private static void blade( final Hero hero, int cell ){
		final ArrayList<Integer> mid = MageArts.lane( hero, cell, MageSpell.MOON_BLADE.range + wide( hero, MageSpell.MOON_BLADE ), 0 );
		final int end = mid.get( mid.size() - 1 );
		final PointF from = hero.sprite.center(), to = MageFX.middle( end );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.2f );
		sweep( hero, mid, from, from, 1f );
		MageFX.fly( FxSheet.M_BLADE, from, to, SPEED, School.MOON.color, new Callback() {
			@Override
			public void call(){
				sweep( hero, mid, to, from, BACK );
				MageFX.fly( FxSheet.M_BLADE, to, hero.sprite.center(), SPEED, School.MOON.color, new Callback() {
					@Override
					public void call(){ done( hero ); }
				} );
			}
		} );
	}

	//칼날이 지나가는 순간마다 하나씩 (start에서 떠난 칼날)
	private static void sweep( final Hero hero, ArrayList<Integer> cells, PointF start, PointF home, final float mult ){
		for (final Char ch : foesIn( cells )) MageFX.after( hero.sprite, Math.max( 0.01f, 0.9f * PointF.distance( start, ch.sprite.center() ) / SPEED ), new Callback() {
			@Override
			public void call(){
				if (!ch.isAlive() || ch.sprite == null) return;
				MageFX.play( FxSheet.M_HIT, ch.sprite.center() );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, mult < 1f ? 1.5f : 1.2f );
				hurt( hero, ch, MageSpell.MOON_BLADE, mult );
			}
		} );
	}

	// ── 달무리: 둘레의 적을 베고 눈길을 홀림
	private static void halo( final Hero hero ){
		final int more = wide( hero, MageSpell.MOON_HALO );
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.MOON_HALO.range + more );
		new SheetFX( more > 0 ? FxSheet.M_HALOB : FxSheet.M_HALO ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.6f );
		MageFX.after( hero.sprite, 0.22f, new Callback() {
			@Override
			public void call(){
				ArrayList<Char> hit = foesIn( cells );
				if (!hit.isEmpty()) Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.3f );
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.MOON_HALO, 1f )) Buff.prolong( ch, Daze.class, 3f );
				done( hero );
			}
		} );
	}

	// ── 달의 자장가: 다칠 때까지 깊은 잠에 빠짐. 보스는 잠들지 않고 느려짐
	private static void lullaby( final Hero hero, final int cell ){
		final ArrayList<Char> hit = foesIn( area( cell, 1 + wide( hero, MageSpell.LULLABY ) ) );
		if (hit.isEmpty()) MageFX.play( FxSheet.M_SLEEP, MageFX.floor( cell ) );
		for (Char ch : hit) MageFX.play( FxSheet.M_SLEEP, MageFX.floor( ch.pos ) );
		Sample.INSTANCE.play( Assets.Sounds.LULLABY, 0.9f, 1.1f );
		MageFX.after( hero.sprite, 0.45f, new Callback() {
			@Override
			public void call(){
				for (Char ch : hit){
					if (!foe( ch )) continue;
					if (boss( ch ) || ch.isImmune( Sleep.class ) || ch.isImmune( MagicalSleep.class )) Buff.prolong( ch, Slow.class, 4f );
					else Slumber.fall( ch );
				}
				done( hero );
			}
		} );
	}

	//달의 잠: 몇 턴이 지나면 얕은 잠으로 바뀜 (그대로 깊이 잠들어 있지 않게)
	public static class Slumber extends FlavourBuff {
		public static final float TURNS = 8f;
		{ type = buffType.NEGATIVE; }

		static void fall( Char ch ){
			if (ch.buff( MagicalSleep.class ) == null) Buff.affect( ch, MagicalSleep.class );
			Buff.prolong( ch, Slumber.class, TURNS );
			if (ch.sprite != null) ch.sprite.showSleep();
		}

		@Override
		public boolean act(){
			Buff.detach( target, MagicalSleep.class );
			return super.act();
		}
	}

	//잠든 적에게는 월광 마법이 더 크게 들어감
	static boolean asleep( Char ch ){ return ch.buff( MagicalSleep.class ) != null; }

	// ── 달의 낙하: 보름달이 통째로 떨어짐
	private static void moonfall( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 + wide( hero, MageSpell.MOONFALL ) );
		final boolean more = wide( hero, MageSpell.MOONFALL ) > 0;
		final PointF at = MageFX.floor( cell );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.9f, 0.7f );
		MageFX.circle( cell, School.MOON );
		MageFX.fall( FxSheet.M_MOON, at, 0.12f, 0.42f, 150, 24, 0, new Callback() {
			@Override
			public void call(){
				new SheetFX( FxSheet.M_CRASH ).at( at ).lay();
				if (more) new SheetFX( FxSheet.M_HALOB ).at( at ).lay();
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.7f );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 0.8f );
				PixelScene.shake( 4, 0.5f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.MOONFALL, ch.pos == cell ? 1f : 0.75f )) Buff.prolong( ch, Vulnerable.class, 4f );
				done( hero );
			}
		} );
	}

	// ── 은빛 거울: 적중한 물리 공격을 하나씩 대신 받고 깨지며 때린 적을 벰
	public static class Mirrors extends Buff {
		public static final int COUNT = 2, TURNS = 15;
		{ type = buffType.POSITIVE; announced = true; }
		private int left = 0, mirrors = 0;
		private MageFX.Orbit look;

		void set(){
			mirrors = COUNT;
			left = TURNS;
			postpone( 1f );
			fx( false );
			fx( true );
		}

		@Override
		public boolean act(){
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		//Hero.defenseProc: 돌려줌: 남은 피해
		static int block( Hero hero, Char enemy, int damage ){
			Mirrors m = hero.buff( Mirrors.class );
			if (m == null || m.mirrors <= 0 || damage <= 0) return damage;
			m.mirrors--;
			if (hero.sprite != null && hero.sprite.parent != null){
				PointF a = hero.sprite.center(), b = enemy.sprite != null ? enemy.sprite.center() : a;
				float d = Math.max( 1f, PointF.distance( a, b ) );
				MageFX.play( FxSheet.M_SHATTER, new PointF( a.x + (b.x - a.x) / d * 8, a.y + (b.y - a.y) / d * 8 ) );
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 1.4f );
			}
			if (m.mirrors <= 0) m.detach();
			else {
				m.fx( false );
				m.fx( true );
				BuffIndicator.refreshHero();
			}
			if (foe( enemy )) hurt( hero, enemy, MageSpell.SILVER_MIRROR, 1f );
			//음수: 맞았을 때의 효과도 일어나지 않음 (Char.attack)
			return -1;
		}

		@Override public int icon(){ return BuffIndicator.MANA_ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.95f, 0.95f, 1f ); }
		@Override public String name(){ return MageSpell.SILVER_MIRROR.title(); }
		@Override public String iconTextDisplay(){ return Integer.toString( mirrors ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", mirrors, MageSpell.SILVER_MIRROR.min( l ), MageSpell.SILVER_MIRROR.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on && (look == null || look.parent == null) && mirrors > 0) look = MageFX.Orbit.on( target.sprite, FxSheet.M_MIRROR, mirrors, 13, 5, -1, 2f, false );
			else if (!on && look != null){ look.killAndErase(); look = null; }
		}
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); b.put( "mirrors", mirrors ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getInt( "left" ); mirrors = b.getInt( "mirrors" ); }
	}

	public static int onHeroDefended( Hero hero, Char enemy, int damage ){ return Mirrors.block( hero, enemy, damage ); }

	// ── 쌍월: 두 초승달이 양쪽에서 맞물려 대상을 두 번 벰
	public static final float SIDE = 0.6f;
	private static void twin( final Hero hero, final int cell ){
		final Char main = Actor.findChar( cell );
		final int more = wide( hero, MageSpell.TWIN_MOON );
		new SheetFX( more > 0 ? FxSheet.M_TWINB : FxSheet.M_TWIN ).at( MageFX.middle( cell ) ).show();
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.2f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1f );
				Sample.INSTANCE.playDelayed( Assets.Sounds.HIT_SLASH, 0.1f, 1f, 1.3f );
				PixelScene.shake( 2, 0.25f );
				for (Char ch : foesIn( area( cell, 1 + more ) )){
					if (ch == main && !hurt( hero, ch, MageSpell.TWIN_MOON, 1f )) continue;
					hurt( hero, ch, MageSpell.TWIN_MOON, SIDE );
				}
				done( hero );
			}
		} );
	}

	// ── 월광곡: 매 턴 달빛이 둘레의 모든 적에게 내리고, 달이 차오를수록 강해짐
	public static class Sonata extends MageArts.Aura {
		private SheetFX moon;
		@Override protected int turns(){ return 6; }
		@Override protected MageSpell spell(){ return MageSpell.MOON_SONATA; }
		private float swell(){ return 0.7f + 0.12f * (turns() - left); }

		@Override
		protected void tick( Hero hero ){
			ArrayList<Char> hit = new ArrayList<>();
			for (Char ch : visibleFoes( hero )) if (Dungeon.level.distance( hero.pos, ch.pos ) <= MageSpell.MOON_SONATA.range) hit.add( ch );
			if (hit.isEmpty()) return;
			int n = 0;
			for (Char ch : hit){
				if (seen( ch.pos )) new SheetFX( FxSheet.M_RAY ).at( MageFX.floor( ch.pos ) ).delay( 0.03f * (n++ % 6) ).show();
				hurt( hero, ch, MageSpell.MOON_SONATA, swell() );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.8f, 0.8f + 0.1f * (turns() - left) );
		}

		@Override public int icon(){ return BuffIndicator.MOON_PHASE + FULL; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.7f, 0.8f, 1f ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", left, Math.round( MageSpell.MOON_SONATA.min( l ) * swell() ), Math.round( MageSpell.MOON_SONATA.max( l ) * swell() ) );
		}
		@Override public void fx( boolean on ){
			if (on && (moon == null || moon.parent == null)) moon = new SheetFX( FxSheet.M_ORB ).on( target.sprite, 0, -target.sprite.bodyHeight() / 2 - 15 ).loop().show();
			else if (!on && moon != null){ moon.killAndErase(); moon = null; }
		}
	}
}
