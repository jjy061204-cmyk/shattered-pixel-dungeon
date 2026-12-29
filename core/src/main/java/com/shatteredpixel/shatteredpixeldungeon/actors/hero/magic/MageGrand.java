/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 대마법사 (12-29, 사용자 요청): 전직하지 않은 채 드워프 왕을 쓰러뜨린 마도사의 특수 전직. 배틀메이지를 뺀 모든 학파에서 기본 마법 하나와 상급 마법 하나씩을 새겨 두고 씀.
 * 고유 효과는 원소 구슬 — 서로 다른 학파의 마법을 이어 쓰면 구슬이 모이고, 다섯이 모이면 전용 마법 '만상 붕괴'로 터뜨림
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Daze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.effects.GrandFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;

import java.util.ArrayList;

public class MageGrand {

	//원소 구슬 하나마다 마법 피해 +4% (특성 +1/2/3%p), 마지막 원소 마법 뒤로 이만큼 지나면 흩어짐
	public static final int ORBS = 5, TURNS = 15, RADIUS = 3, ENGRAVE_TURNS = 5;
	public static final float BONUS = 0.04f;

	public static boolean is( Hero hero ){ return School.of( hero ) == School.GRAND; }

	// ───── 새겨 둔 마법 (12-29 밤, 사용자 요청): 학파마다 기본 하나와 상급 하나만 쓸 수 있음. 적이 보이지 않을 때 다른 것으로 바꿔 새김 ─────
	//처음에 새겨져 있는 것 (School.elements() 차례의 order). 저장은 Mana에
	public static final int[] LOW = { 0, 0, 0, 1, 0, 1, 0, 1, 2, 1, 0 }, HIGH = { 6, 7, 6, 7, 6, 7, 7, 6, 7, 6, 7 };

	public static boolean engraved( Hero hero, MageSpell s ){
		Mana m = Mana.of( hero );
		int i = s.school == null ? -1 : s.school.ordinal();
		return m != null && i >= 0 && i < LOW.length && (s.advanced() ? m.high : m.low)[i] == s.order;
	}

	public static MageSpell engraved( Hero hero, School school, boolean advanced ){
		for (MageSpell s : MageSpell.ofSchool( school, advanced )) if (engraved( hero, s )) return s;
		return null;
	}

	//학파마다 새겨 둔 마법 (기본이나 상급만)
	public static ArrayList<MageSpell> engraved( Hero hero, boolean advanced ){
		ArrayList<MageSpell> l = new ArrayList<>();
		for (School s : School.elements()) if (engraved( hero, s, advanced ) != null) l.add( engraved( hero, s, advanced ) );
		return l;
	}

	//바꿔 새길 수 없으면 까닭
	public static String cantEngrave( Hero hero, MageSpell s ){
		if (!hero.ready) return "engrave_busy";
		if (hero.visibleEnemies() > 0) return "engrave_enemy";
		return s.reached( hero ) ? null : "not_learned";
	}

	public static void engrave( Hero hero, MageSpell s ){
		Mana m = Mana.of( hero );
		if (!is( hero ) || m == null || s.school == null || s.school.ordinal() >= LOW.length || engraved( hero, s )) return;
		String why = cantEngrave( hero, s );
		if (why != null){
			GLog.w( Messages.get( MageCast.class, why ) );
			return;
		}
		MageSpell old = engraved( hero, s.school, s.advanced() );
		(s.advanced() ? m.high : m.low)[s.school.ordinal()] = s.order;
		//행동 버튼과 퀵슬롯에 있던 것도 함께 바뀜
		if (m.quick() == old) m.setQuick( s );
		SkillSlot.replace( old, s );
		hero.sprite.operate( hero.pos );
		MageFX.circle( hero.sprite, s.school );
		Sample.INSTANCE.play( Assets.Sounds.READ );
		GLog.p( Messages.get( MageCast.class, "engraved", s.title() ) );
		hero.spendAndNext( ENGRAVE_TURNS );
	}

	public static float bonus( Hero hero ){ return BONUS + 0.01f * hero.pointsInTalent( Talent.ELEMENT_RESONANCE ); }

	//흐르는 술식: 바로 앞에 쓴 것과 다른 학파의 마법이면 마나 소모 -6/12/18%
	public static float costMult( Hero hero, MageSpell s ){
		if (!is( hero ) || s.school == null || s.school == School.GRAND) return 1f;
		Orbs o = hero.buff( Orbs.class );
		return o != null && o.last() != s.school ? 1f - 0.06f * hero.pointsInTalent( Talent.SHIFTING_FORMULA ) : 1f;
	}

	//만상의 극의: 만상 붕괴의 피해 +15/30/45%
	private static float mastery( Hero hero ){ return 1f + 0.15f * hero.pointsInTalent( Talent.COLLAPSE_MASTERY ); }

	static float damageMult( Hero hero, MageSpell s ){
		if (!is( hero )) return 1f;
		if (s == MageSpell.COLLAPSE) return mastery( hero );
		Orbs o = hero.buff( Orbs.class );
		return o == null ? 1f : 1f + bonus( hero ) * o.size();
	}

	static String blocked( Hero hero, MageSpell s ){
		return s == MageSpell.COLLAPSE && Orbs.size( hero ) < ORBS ? "few_orbs" : null;
	}

	//MageCast.begin
	static void onCast( Hero hero, MageSpell s ){
		if (!is( hero ) || s.school == null || s.school == School.GRAND) return;
		Orbs o = hero.buff( Orbs.class );
		if (o == null){
			o = Buff.affect( hero, Orbs.class );
			o.postponed();
		}
		o.gather( s.school );
	}

	static void cast( final Hero hero, final int cell ){
		Orbs o = hero.buff( Orbs.class );
		final ArrayList<School> five = o == null ? new ArrayList<School>() : new ArrayList<>( o.list );
		if (o != null) o.release();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.6f );
		final ArrayList<Integer> cells = MageCast.area( cell, RADIUS );
		GrandFX.collapse( hero, cell, five, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 5, 0.7f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.8f );
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 0.7f );
				if (five.contains( School.WATER )) MageCast.wet( cells );
				for (Char ch : MageCast.foesIn( cells )){
					boolean near = Dungeon.level.distance( cell, ch.pos ) <= 1;
					if (MageCast.hurt( hero, ch, MageSpell.COLLAPSE, near ? 1f : 0.75f )) for (School s : five) mark( hero, ch, s, cell );
				}
				MageCast.done( hero );
			}
		} );
	}

	//모인 원소마다 해로운 효과 하나씩
	private static void mark( Hero hero, Char ch, School s, int cell ){
		if (!ch.isAlive()) return;
		boolean boss = Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS );
		switch (s){
			case FIRE:    MageCast.burn( ch ); break;
			case ICE:     MageCast.chill( ch, 5f ); break;
			case STORM:   Buff.prolong( ch, Paralysis.class, boss ? 1f : 3f ); break;
			case EARTH:   Buff.prolong( ch, Roots.class, boss ? 2f : 4f ); break;
			case STEEL:   Buff.affect( ch, Bleeding.class ).set( 4 + MageCast.lvl( hero ) ); break;
			case WIND:    MageCast.push( ch, cell, 2 ); break;
			case STAR:    Buff.prolong( ch, Vulnerable.class, 5f ); break;
			case ECLIPSE: Buff.prolong( ch, Weakness.class, 5f ); break;
			case MOON:    Buff.prolong( ch, Daze.class, 4f ); break;
			case SUN:     Buff.prolong( ch, Blindness.class, boss ? 2f : 4f ); break;
			default:      break;   //수류학파는 바닥을 물로 적심
		}
	}

	public static class Orbs extends Buff {

		{ type = buffType.POSITIVE; }

		//먼저 모인 것부터
		private final ArrayList<School> list = new ArrayList<>();
		private School last = null;
		private int left = TURNS;
		private GrandFX.Ring look = null;

		public static int size( Hero hero ){
			Orbs o = hero == null ? null : hero.buff( Orbs.class );
			return o == null ? 0 : o.list.size();
		}

		public int size(){ return list.size(); }
		public School last(){ return last; }
		public boolean has( School s ){ return list.contains( s ); }

		//쓴 턴은 세지 않음
		void postponed(){ postpone( 1f ); }

		void gather( School s ){
			last = s;
			left = TURNS;
			boolean full = list.size() >= ORBS;
			if (!list.contains( s )){
				if (full) list.remove( 0 );
				list.add( s );
				fx( true );
				if (!full && list.size() == ORBS){
					GrandFX.ready( target.sprite );
					Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.4f );
				}
			}
			BuffIndicator.refreshHero();
		}

		//만상 붕괴: 구슬이 손을 떠남
		void release(){
			if (look != null) look.vanish();
			look = null;
			detach();
		}

		@Override
		public boolean act(){
			if (!is( (Hero) target ) || --left <= 0) detach();
			else {
				fx( true );
				BuffIndicator.refreshHero();
			}
			spend( TICK );
			return true;
		}

		@Override
		public void fx( boolean on ){
			if (on){
				if (target.sprite == null) return;   //층에 막 들어선 때에는 아직 화면에 얹히기 전일 수 있음
				if (look == null || look.parent == null) look = GrandFX.Ring.around( target.sprite );
				look.show( list );
			} else if (look != null){
				look.end();
				look = null;
			}
		}

		@Override public int icon(){ return BuffIndicator.ORBS; }
		@Override public void tintIcon( Image icon ){ if (last != null && list.size() < ORBS) icon.hardlight( last.color ); }
		@Override public String iconTextDisplay(){ return Integer.toString( list.size() ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }

		@Override
		public String desc(){
			String names = "";
			for (School s : list) names += (names.isEmpty() ? "" : ", ") + s.sub.title();
			return Messages.get( this, "desc", list.size(), ORBS, names, Math.round( 100 * bonus( (Hero) target ) * list.size() ), left )
					+ (list.size() >= ORBS ? "\n\n" + Messages.get( this, "ready" ) : "");
		}

		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			String[] names = new String[list.size()];
			for (int i = 0; i < names.length; i++) names[i] = list.get( i ).name();
			b.put( "orbs", names );
			b.put( "left", left );
			if (last != null) b.put( "last", last.name() );
		}

		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			list.clear();
			String[] names = b.getStringArray( "orbs" );
			if (names != null) for (String n : names) if (named( n ) != null) list.add( named( n ) );
			left = b.getInt( "left" );
			last = b.contains( "last" ) ? named( b.getString( "last" ) ) : null;
		}
	}

	public static School named( String name ){
		for (School s : School.elements()) if (s.name().equals( name )) return s;
		return null;
	}
}
