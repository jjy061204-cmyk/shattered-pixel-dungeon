/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 새 무색 마법 (12-29 밤, 사용자 요청). 모든 마도사: 마력 파동 · 마법의 손 · 마력 감지 (레벨에 따라) / 대마법사만: 마력 광선 · 무영창 · 주문 방벽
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MindVision;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.PinCushion;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.AntiMagic;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;

import java.util.ArrayList;

import static com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast.*;

public class MageFree {

	public static final int PUSH = 3, SENSE_RANGE = 8, QUICK_SPELLS = 3, QUICK_TURNS = 20;
	public static final float SENSE_TURNS = 4f, WARD_TURNS = 8f, WARD_BLOCK = 0.5f;

	static void cast( Hero hero, MageSpell s, int cell ){
		switch (s){
			case PULSE:      pulse( hero ); break;
			case MAGE_HAND:  hand( hero, cell ); break;
			case SENSE:      sense( hero ); break;
			case ARCANE_RAY: ray( hero, cell ); break;
			case QUICKEN:
				Buff.affect( hero, Quicken.class ).set();
				body( hero, FxSheet.A_QUICK );
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.9f, 1.5f );
				done( hero );
				break;
			case SPELL_WARD:
				Buff.affect( hero, Ward.class, WARD_TURNS + 1f );
				body( hero, FxSheet.A_WARD );
				Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.8f, 1.4f );
				done( hero );
				break;
			default: done( hero );
		}
	}

	// ── 마력 파동: 인접한 적을 모두 밀쳐 냄
	private static void pulse( final Hero hero ){
		new SheetFX( FxSheet.A_PULSE ).at( hero.sprite.center() ).show();
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.5f );
		MageFX.after( hero.sprite, 0.08f, new Callback() {
			@Override
			public void call(){
				for (int i : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( hero.pos + i );
					if (foe( ch ) && hurt( hero, ch, MageSpell.PULSE, 1f )) push( ch, hero.pos, PUSH );
				}
				done( hero );
			}
		} );
	}

	// ── 마법의 손: 멀리 있는 물건을 가져오거나, 적을 곁으로 끌어당김
	//쓸 수 없으면 그 까닭 (MageCast.resolve — 마나를 쓰기 전에)
	static String unreachable( Hero hero, int cell ){
		Char ch = Actor.findChar( cell );
		if (foe( ch )){
			if (ch.buff( PinCushion.class ) != null) return null;
			if (Dungeon.level.adjacent( hero.pos, cell )) return "hand_near";
			return heavy( ch ) || spot( hero, ch ) == -1 ? "hand_heavy" : null;
		}
		Heap h = Dungeon.level.heaps.get( cell );
		return h == null || h.isEmpty() ? "hand_none" : h.type != Heap.Type.HEAP ? "hand_heavy" : null;
	}

	private static boolean heavy( Char ch ){
		return Char.hasProp( ch, Char.Property.IMMOVABLE ) || Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS );
	}

	//끌려올 자리: 영웅에게 인접한 빈칸 가운데 적에게 가장 가까운 곳
	private static int spot( Hero hero, Char ch ){
		int best = -1;
		for (int i : PathFinder.NEIGHBOURS8){
			int c = hero.pos + i;
			if (!Dungeon.level.insideMap( c ) || !Dungeon.level.passable[c] || Dungeon.level.avoid[c] || Actor.findChar( c ) != null) continue;
			if (Char.hasProp( ch, Char.Property.LARGE ) && !Dungeon.level.openSpace[c]) continue;
			if (best == -1 || Dungeon.level.trueDistance( c, ch.pos ) < Dungeon.level.trueDistance( best, ch.pos )) best = c;
		}
		return best;
	}

	private static void hand( final Hero hero, final int cell ){
		final PointF a = hero.sprite.center(), b = MageFX.middle( cell );
		reach( a, b, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( cell );
				Sample.INSTANCE.play( Assets.Sounds.MISS, 0.8f, 1.3f );
				if (foe( ch ) && ch.buff( PinCushion.class ) == null){
					int to = spot( hero, ch );
					if (to == -1){
						done( hero );
						return;
					}
					int from = ch.pos;
					ch.pos = to;
					Actor.add( new Pushing( ch, from, to ) );
					Dungeon.level.occupyCell( ch );
					Dungeon.observe();
				} else if (ch != null && ch.buff( PinCushion.class ) != null){
					//몸에 박힌 투척 무기를 모두 뽑아 옴
					while (ch.buff( PinCushion.class ) != null){
						Item item = ch.buff( PinCushion.class ).grabOne();
						if (!take( hero, item, cell )){
							Dungeon.level.drop( item, cell ).sprite.drop();
							break;
						}
					}
				} else {
					Heap h = Dungeon.level.heaps.get( cell );
					while (h != null && h.type == Heap.Type.HEAP && !h.isEmpty()){
						if (!take( hero, h.peek(), cell )){
							if (h.sprite != null) h.sprite.drop();
							GLog.w( Messages.get( MageCast.class, "hand_full" ) );
							break;
						}
						h.pickUp();
					}
				}
				done( hero );
			}
		} );
	}

	//줍는 데 드는 시간은 시전에 포함됨
	private static boolean take( Hero hero, Item item, int cell ){
		if (!item.doPickUp( hero, cell )) return false;
		hero.spend( -item.pickupDelay() );
		GLog.i( Messages.capitalize( Messages.get( hero, "you_now_have", item.name() ) ) );
		return true;
	}

	//손이 뻗어 나갔다 돌아옴
	private static void reach( final PointF a, final PointF b, final Callback grab ){
		final SheetFX im = new SheetFX( FxSheet.A_HAND ).at( a ).loop();
		final float time = Math.max( 0.1f, PointF.distance( a, b ) / 300f );
		Group g = new Group(){
			private float t = 0;
			private boolean told = false;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				float p = t < time ? t / time : Math.max( 0, 1f - (t - time) / (time * 1.2f) );
				im.at( a.x + (b.x - a.x) * p, a.y + (b.y - a.y) * p );
				im.alpha( t < time ? 1f : Math.min( 1f, p * 2 ) );
				if (t >= time && !told){
					told = true;
					grab.call();
				}
				if (t >= time * 2.2f) killAndErase();
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		g.add( im );
		GameScene.effectGizmo( g );
	}

	// ── 마력 감지: 층 안의 모든 적을 잠시 느끼고, 가까운 비밀을 찾아냄
	private static void sense( Hero hero ){
		body( hero, FxSheet.A_SENSE );
		Sample.INSTANCE.play( Assets.Sounds.SECRET, 0.9f, 1.1f );
		Buff.affect( hero, MindVision.class, SENSE_TURNS );
		boolean found = false;
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (!Dungeon.level.secret[i] || Dungeon.level.distance( hero.pos, i ) > SENSE_RANGE) continue;
			int old = Dungeon.level.map[i];
			if ((Terrain.flags[old] & Terrain.SECRET) == 0) continue;
			Dungeon.level.discover( i );
			GameScene.discoverTile( i, old );
			Dungeon.level.mapped[i] = true;
			found = true;
		}
		if (found) GLog.p( Messages.get( MageCast.class, "sense_found" ) );
		Dungeon.observe();
		GameScene.updateFog();
		done( hero );
	}

	// ── 마력 광선: 벽까지 곧게 뻗어 줄 위의 적을 모두 꿰뚫음
	private static void ray( final Hero hero, int cell ){
		final ArrayList<Integer> lane = MageArts.lane( hero, cell, 99, 0 );
		final PointF a = hero.sprite.center(), b = MageFX.middle( lane.get( lane.size() - 1 ) );
		final SheetFX im = new SheetFX( FxSheet.A_RAY ).at( a );
		im.origin.set( FxSheet.A_RAY.ox, FxSheet.A_RAY.oy );
		im.angle = SheetFX.angle( a, b );
		im.scale.x = (PointF.distance( a, b ) + 6) / (FxSheet.A_RAY.w - 4);
		im.show();
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.12f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 2, 0.3f );
				MageFX.burst( b );
				for (Char ch : foesIn( lane )){
					if (ch.sprite != null) MageFX.burst( ch.sprite.center() );
					hurt( hero, ch, MageSpell.ARCANE_RAY, 1f );
				}
				done( hero );
			}
		} );
	}

	// ── 무영창: 다음 세 마법은 턴을 쓰지 않음
	public static class Quicken extends Buff {
		{ type = buffType.POSITIVE; announced = true; }

		private int casts = QUICK_SPELLS, left = QUICK_TURNS;
		private boolean now = false;
		private MageFX.Orbit runes = null;
		private int shown = 0;

		void set(){
			casts = QUICK_SPELLS;
			left = QUICK_TURNS;
			now = false;
			postpone( 1f );
			fx( true );
		}

		//MageCast.begin
		static void onCast( Hero hero, MageSpell s ){
			Quicken q = hero.buff( Quicken.class );
			if (q == null || s == MageSpell.QUICKEN) return;
			q.now = true;
			q.casts--;
			q.fx( true );
		}

		//MageCast.done: 이번 마법이 턴을 쓰지 않는지
		static boolean free( Hero hero ){
			Quicken q = hero.buff( Quicken.class );
			if (q == null || !q.now) return false;
			q.now = false;
			if (q.casts <= 0) q.detach();
			BuffIndicator.refreshHero();
			return true;
		}

		@Override
		public boolean act(){
			if (--left <= 0) detach();
			else fx( true );
			spend( TICK );
			return true;
		}

		@Override
		public void fx( boolean on ){
			if (on && casts > 0){
				if (target.sprite == null || runes != null && runes.parent != null && shown == casts) return;
				if (runes != null) runes.killAndErase();
				shown = casts;
				runes = MageFX.Orbit.on( target.sprite, FxSheet.A_RUNE, casts, 11, 4, -1, 3.2f, false );
			} else if (runes != null){
				runes.killAndErase();
				runes = null;
			}
		}

		@Override public int icon(){ return BuffIndicator.HASTE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.5f, 0.85f, 1.4f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( casts ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (QUICK_TURNS - left) / (float) QUICK_TURNS ); }
		@Override public String desc(){ return Messages.get( this, "desc", casts, left ); }
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "casts", casts ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); casts = b.getInt( "casts" ); left = b.getInt( "left" ); }
	}

	// ── 주문 방벽: 마법 피해를 반으로 줄이고, 막아 낸 만큼을 마나로 (MagusTalents.onHeroDamaged)
	public static class Ward extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.45f, 0.8f, 1.4f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (WARD_TURNS - visualcooldown()) / WARD_TURNS ); }
		@Override public String desc(){ return Messages.get( this, "desc", Math.round( 100 * WARD_BLOCK ), dispTurns() ); }
	}

	public static int ward( Hero hero, int dmg, Object src ){
		if (dmg <= 0 || src == null || hero.buff( Ward.class ) == null || !AntiMagic.RESISTS.contains( src.getClass() )) return dmg;
		int block = Math.max( 1, Math.round( dmg * WARD_BLOCK ) );
		Mana m = Mana.of( hero );
		if (m != null) m.gain( (block + 1) / 2 );
		if (hero.sprite != null && hero.sprite.parent != null) new SheetFX( FxSheet.A_WARD ).on( hero.sprite, 0, 0 ).fade( 0.7f ).pace( 1.5f ).show();
		return dmg - block;
	}
}
