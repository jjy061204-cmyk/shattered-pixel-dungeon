/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검술 기술 (12-25): 기세를 써서 펼침. 갈래마다 셋
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.OathShield;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Daze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Posture;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.SaintFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Swift;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.AttackIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.Delayer;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public enum SwordArt {

	//북부 제식 검술
	FRONT_CUT   ( SwordStyle.NORTH, 2, Aim.FOE ),
	SHOULDER    ( SwordStyle.NORTH, 2, Aim.FOE ),
	DRILL_COMBO ( SwordStyle.NORTH, 4, Aim.FOE ),
	//남부 쾌검술
	STEP_IN     ( SwordStyle.SOUTH, 2, Aim.LEAP ),
	TRIPLE_CUT  ( SwordStyle.SOUTH, 3, Aim.FOE ),
	WILD_DANCE  ( SwordStyle.SOUTH, 5, Aim.NONE ),
	//동방 발도술
	CRESCENT    ( SwordStyle.EAST, 2, Aim.FOE ),
	FLASH_CUT   ( SwordStyle.EAST, 3, Aim.DASH ),
	VOID_CUT    ( SwordStyle.EAST, 5, Aim.FOE ),
	//왕실 근위 검술
	GUARD_OATH  ( SwordStyle.ROYAL, 2, Aim.NONE ),
	RETRIBUTION ( SwordStyle.ROYAL, 3, Aim.FOE ),
	BULWARK     ( SwordStyle.ROYAL, 6, Aim.NONE ),
	//서부 쌍검술
	SCISSOR_CUT ( SwordStyle.TWIN, 2, Aim.FOE ),
	BLADE_THROW ( SwordStyle.TWIN, 3, Aim.THROW ),
	WHIRL_CUT   ( SwordStyle.TWIN, 5, Aim.NONE ),
	//변경 중검술
	EARTH_SPLIT ( SwordStyle.HEAVY, 2, Aim.FOE ),
	GREAT_SWEEP ( SwordStyle.HEAVY, 3, Aim.NONE ),
	WALL_BREAKER( SwordStyle.HEAVY, 5, Aim.FOE ),
	//검성의 무극검 (12-29)
	SWORD_VEIL  ( SwordStyle.SAINT, 2, Aim.NONE ),
	MIND_SWORD  ( SwordStyle.SAINT, 3, Aim.MIND ),
	SKY_RIFT    ( SwordStyle.SAINT, 4, Aim.LINE ),
	MYRIAD_BLADES( SwordStyle.SAINT, 6, Aim.NONE );

	//FOE 닿는 적 하나 · LEAP 몇 타일 안의 적에게 파고듦 · DASH 곧은 길의 빈 자리 · THROW 곧은 길로 던져 닿는 적 · MIND 몇 타일 안에 보이는 적 · LINE 뻗어 나갈 쪽 · NONE 고르지 않음
	public enum Aim { FOE, LEAP, DASH, THROW, MIND, LINE, NONE }

	public static final int ICON_BASE = 224, TWIN_ICONS = 188, HEAVY_ICONS = 195, SAINT_ICONS = 205;
	//검성의 기술: 심검·파공참·만검귀종의 거리와 위력, 만검귀종의 검의 수
	public static final int MYRIAD_RANGE = 5, MYRIAD_HITS = 3;
	public static final float VEIL_CUT = 0.8f, MIND = 1.5f, RIFT = 1.3f, MYRIAD = 0.7f;

	public final SwordStyle style;
	public final int cost;
	public final Aim aim;

	SwordArt( SwordStyle style, int cost, Aim aim ){
		this.style = style;
		this.cost = cost;
		this.aim = aim;
	}

	public int icon(){ return style == SwordStyle.SAINT ? SAINT_ICONS + ordinal() - SWORD_VEIL.ordinal() : style == SwordStyle.HEAVY ? HEAVY_ICONS + ordinal() - EARTH_SPLIT.ordinal() : style == SwordStyle.TWIN ? TWIN_ICONS + ordinal() - SCISSOR_CUT.ordinal() : ICON_BASE + ordinal(); }

	public String title(){ return Messages.get( SwordArt.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }

	public String desc( Hero hero ){
		String k = name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc";
		if (this == STEP_IN || this == FLASH_CUT || this == BLADE_THROW) return Messages.get( SwordArt.class, k, range( hero ) );
		if (this == GUARD_OATH) return Messages.get( SwordArt.class, k, OathShield.layer( hero ), OathShield.LAYERS, (int) OathShield.DURATION );
		if (style == SwordStyle.SAINT){
			float p = 100 * KnightTalents.swordTruth( hero );
			if (this == SWORD_VEIL) return Messages.get( SwordArt.class, k, Math.round( VEIL_CUT * p ), Swordsmanship.VEIL_TURNS, Swordsmanship.VEIL + KnightTalents.veilBonus( hero ) );
			if (this == MIND_SWORD) return Messages.get( SwordArt.class, k, range( hero ), Math.round( MIND * p ) );
			if (this == SKY_RIFT) return Messages.get( SwordArt.class, k, range( hero ), Math.round( RIFT * p ) );
			return Messages.get( SwordArt.class, k, MYRIAD_RANGE, MYRIAD_HITS, Math.round( MYRIAD * p ), myriadShield( hero ) );
		}
		if (this == BULWARK) {
			float p = KnightTalents.bulwarkPower( hero );
			return Messages.get( SwordArt.class, k, KnightTalents.bulwarkTurns( hero ) ) + (p > 0 ? " " + Messages.get( SwordArt.class, "bulwark_power", Math.round( 100 * p ) ) : "");
		}
		return Messages.get( SwordArt.class, k );
	}

	public int range( Hero hero ){ return this == STEP_IN ? 3 + KnightTalents.stepBonus( hero ) : this == BLADE_THROW ? 5 + KnightTalents.throwBonus( hero ) : style == SwordStyle.SAINT ? 6 : 4; }

	//만검귀종: 벤 적 하나마다 얻는 방어막
	private static int myriadShield( Hero hero ){ return 3 + hero.lvl / 5; }

	public static ArrayList<SwordArt> of( SwordStyle style ){
		ArrayList<SwordArt> l = new ArrayList<>();
		for (SwordArt a : values()) if (a.style == style) l.add( a );
		return l;
	}

	public boolean canUse( Hero hero ){
		Swordsmanship s = Swordsmanship.of( hero );
		return s != null && s.momentum() >= cost && hero.ready;
	}

	private static boolean foe( Char ch ){ return ch != null && Char.foeTarget( ch ) && ch != Dungeon.hero; }

	private boolean valid( Hero hero, Char ch ){
		if (!foe( ch ) || !Dungeon.level.heroFOV[ch.pos] || hero.isCharmedBy( ch )) return false;
		if (aim == Aim.MIND || aim == Aim.LINE) return Dungeon.level.distance( hero.pos, ch.pos ) <= range( hero );
		if (aim == Aim.THROW) return Dungeon.level.distance( hero.pos, ch.pos ) <= range( hero ) && flight( hero, ch ).collisionPos == ch.pos;
		return aim == Aim.LEAP ? Dungeon.level.distance( hero.pos, ch.pos ) <= range( hero ) + 1 : hero.canAttack( ch );
	}

	public void use( final Hero hero ){
		final Swordsmanship s = Swordsmanship.of( hero );
		if (s == null || !hero.ready) return;
		if (s.momentum() < cost){
			GLog.w( Messages.get( SwordArt.class, "no_momentum", cost ) );
			return;
		}
		if (aim == Aim.NONE){
			perform( hero, s, null, hero.pos );
			return;
		}
		//고를 적이 하나뿐이면 바로
		if (aim == Aim.FOE || aim == Aim.MIND){
			ArrayList<Char> near = new ArrayList<>();
			for (Mob m : Dungeon.level.mobs) if (valid( hero, m )) near.add( m );
			if (near.isEmpty()){
				GLog.w( Messages.get( SwordArt.class, "no_foe" ) );
				return;
			}
			Char last = QuickSlotButton.lastTarget;
			if (near.size() == 1 || near.contains( last )){
				Char t = near.size() == 1 ? near.get( 0 ) : last;
				perform( hero, s, t, t.pos );
				return;
			}
		}
		GameScene.selectCell( new CellSelector.Listener() {
			@Override
			public void onSelect( Integer picked ){
				if (picked == null || picked == hero.pos || s.momentum() < cost) return;
				final int cell = picked;
				if (aim == Aim.DASH){
					boolean ok = Dungeon.level.heroFOV[cell] && Dungeon.level.passable[cell] && !Dungeon.level.avoid[cell] && Actor.findChar( cell ) == null
							&& Dungeon.level.distance( hero.pos, cell ) <= range( hero ) && !hero.rooted
							&& new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID | Ballistica.STOP_TARGET ).collisionPos == cell;
					if (!ok) GLog.w( Messages.get( SwordArt.class, "bad_dash", range( hero ) ) );
					else perform( hero, s, null, cell );
					return;
				}
				if (aim == Aim.LINE){
					if (Dungeon.level.solid[new Ballistica( hero.pos, cell, Ballistica.WONT_STOP ).path.get( 1 )]) GLog.w( Messages.get( SwordArt.class, "no_room" ) );
					else perform( hero, s, null, cell );
					return;
				}
				Char ch = Actor.findChar( cell );
				if (!valid( hero, ch )) GLog.w( Messages.get( SwordArt.class, "bad_foe" ) );
				else perform( hero, s, ch, cell );
			}
			@Override
			public String prompt(){ return Messages.get( SwordArt.class, "prompt", title() ); }
		} );
		//퀵슬롯에 등록했으면 겨눌 만한 적에게 조준 표시가 뜨고, 같은 칸을 한 번 더 누르면 바로 씀
		int slot = SkillSlot.find( this );
		Char mark = slot == -1 || aim == Aim.DASH ? null : suggest( hero );
		if (mark != null){
			QuickSlotButton.target( mark );
			QuickSlotButton.useTargeting( slot );
		}
	}

	// ─────────────────────────────── 펼치기

	private void perform( final Hero hero, final Swordsmanship s, final Char foe, final int cell ){
		int land = -1;
		if (this == STEP_IN){
			land = landing( hero, foe );
			if (land < 0){
				GLog.w( Messages.get( SwordArt.class, "no_room" ) );
				return;
			}
		}
		if ((this == WHIRL_CUT || this == GREAT_SWEEP) && around( hero ).isEmpty()){
			GLog.w( Messages.get( SwordArt.class, "no_foe" ) );
			return;
		}
		if (this == MYRIAD_BLADES && seen( hero, MYRIAD_RANGE ).isEmpty()){
			GLog.w( Messages.get( SwordArt.class, "no_foe" ) );
			return;
		}
		s.spendMomentum( cost );
		s.setLastArt( this );
		Invisibility.dispel();
		//앞에 쓴 능력(공방일체 따위)의 몸짓이 남아 있으면, 그 몸짓이 끝나며 기술이 터지기 전에 조작이 돌아옴
		hero.sprite.idle();
		switch (this){
			case FRONT_CUT:   swing( hero, s, foe, 1.3f, true, 1, new Hit(){ public void on( Char e ){ if (e.isAlive()) Buff.prolong( e, Vulnerable.class, 3f ); } } ); break;
			case SHOULDER:    swing( hero, s, foe, 0.6f, true, 1, new Hit(){ public void on( Char e ){ shove( hero, e ); } } ); break;
			case DRILL_COMBO: swing( hero, s, foe, 0.7f, false, 3, null ); break;
			case STEP_IN: {
				final int to = land;
				hero.busy();
				hero.sprite.jump( hero.pos, to, 0, 0.12f, new Callback() {
					@Override
					public void call(){
						hero.move( to, false );
						Dungeon.level.occupyCell( hero );
						Dungeon.observe();
						GameScene.updateFog();
						swing( hero, s, foe, 1f, true, 1, null );
					}
				} );
				break;
			}
			case TRIPLE_CUT:  swing( hero, s, foe, 0.6f, false, 3, null ); break;
			case WILD_DANCE:  dance( hero, s, 7 ); break;
			case CRESCENT: {
				final ArrayList<Char> side = new ArrayList<>();
				for (int c : Lifeline.slashSides( hero.pos, foe.pos, Dungeon.level.width(), Dungeon.level.length() )){
					Char o = Actor.findChar( c );
					if (foe( o ) && o != foe) side.add( o );
				}
				swing( hero, s, foe, 1f, true, 1, new Hit(){ public void on( Char e ){
					for (Char o : side) if (o.isAlive()) hero.attack( o, 1f, 0, Char.INFINITE_ACCURACY );
				} } );
				break;
			}
			case FLASH_CUT:   flash( hero, s, cell ); break;
			case VOID_CUT:
				//한순간 고요해진 뒤에 벰
				hero.busy();
				hero.sprite.turnTo( hero.pos, foe.pos );
				SwordStyleFX.still( hero, foe.sprite );
				hero.sprite.parent.add( new Delayer( SwordStyleFX.STILL ){
					@Override
					protected void onComplete(){
						super.onComplete();
						swing( hero, s, foe, 2.5f, true, 1, new Hit(){ public void on( Char e ){ if (!e.isAlive()) s.gainMomentum( 3 ); } } );
					}
				} );
				break;
			case GUARD_OATH: {
				//한 겹씩 세 겹까지. 방어 자세에서는 바로 집중하고, 공격 자세에서는 응징이 강해짐
				OathShield.gain( hero, OathShield.layer( hero ) );
				if (s.guarding()) s.swearFocus();
				if (s.attacking()) s.addGrudge();
				SwordStyleFX.oath( hero.sprite );
				hero.sprite.operate( hero.pos );
				Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.8f );
				hero.spendAndNext( 1f );
				break;
			}
			case SCISSOR_CUT: swing( hero, s, foe, 0.75f, true, 1, new Hit(){ public void on( Char e ){
				if (e.isAlive() && other( hero, s, e, 0.75f ) && e.isAlive()) Buff.affect( e, Bleeding.class ).set( 2 + hero.lvl / 4f );
			} } ); break;
			case BLADE_THROW: hurl( hero, s, foe ); break;
			case WHIRL_CUT:   whirl( hero, s ); break;
			case EARTH_SPLIT: {
				final ArrayList<Integer> run = beyond( hero, foe, 3 );
				swing( hero, s, foe, 1.2f, true, 1, new Hit(){ public void on( Char e ){
					if (e.isAlive()) Buff.prolong( e, Cripple.class, 3f );
					SwordStyleFX.rift( foe.pos, run );
					for (int c : run){
						Char o = Actor.findChar( c );
						if (!foe( o ) || o == foe) continue;
						if (hero.attack( o, 0.8f, 0, Char.INFINITE_ACCURACY )) KnightTalents.onArtHit( hero, o );
						if (o.isAlive()) Buff.prolong( o, Cripple.class, 3f );
					}
				} } );
				break;
			}
			case GREAT_SWEEP: sweep( hero, s ); break;
			case WALL_BREAKER: {
				final boolean open = foe.buff( Posture.Toppled.class ) != null;
				//무기를 머리 위까지 들어 올린 뒤에 내리찍음
				hero.busy();
				hero.sprite.idle();   //앞 턴의 몸짓(마시기 따위)이 남아 있다가 끝나면 차례를 넘겨 버리므로 치워 둠
				hero.sprite.turnTo( hero.pos, foe.pos );
				SwordStyleFX.heave( hero, foe.sprite, open );
				hero.sprite.parent.add( new Delayer( SwordStyleFX.HEAVE ){
					@Override
					protected void onComplete(){
						super.onComplete();
						swing( hero, s, foe, open ? 3f : 2f, true, 1, new Hit(){ public void on( Char e ){
							Posture.shatter( hero, e );
							int n = 0;
							for (int i : PathFinder.NEIGHBOURS8){
								Char o = Actor.findChar( foe.pos + i );
								if (!foe( o ) || o == foe) continue;
								SwordStyleFX.debris( foe.sprite, o.sprite, n++ );
								if (hero.attack( o, 0.6f, 0, Char.INFINITE_ACCURACY )) KnightTalents.onArtHit( hero, o );
							}
						} } );
					}
				} );
				break;
			}
			case SWORD_VEIL:    veil( hero, s ); break;
			case MIND_SWORD:    mind( hero, s, foe ); break;
			case SKY_RIFT:      rift( hero, s, cell ); break;
			case MYRIAD_BLADES: myriad( hero, s ); break;
			case RETRIBUTION: swing( hero, s, foe, (1f + 0.3f * s.takeGrudge()) * KnightTalents.sternBlow( hero ), true, 1, null ); break;
			case BULWARK:
				Buff.affect( hero, Swordsmanship.Bulwark.class, KnightTalents.bulwarkTurns( hero ) ).power = KnightTalents.bulwarkPower( hero );
				hero.sprite.operate( hero.pos );
				SwordStyleFX.wall( hero.sprite );
				Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.6f );
				hero.spendAndNext( 1f );
				break;
		}
	}

	private interface Hit { void on( Char enemy ); }

	//걸리는 시간은 베기 전에 정해 두므로, 찰나의 마법부여가 발동했으면 여기서 줄임
	private static void done( Hero hero, float delay ){ hero.spendAndNext( Swift.hasten( hero, delay ) ); }

	//times번 이어 벰. 걸리는 시간은 공격 한 번
	private void swing( final Hero hero, final Swordsmanship s, final Char foe, final float mult, final boolean sure, final int times, final Hit then ){
		final float delay = hero.attackDelay();
		hero.busy();
		AttackIndicator.target( foe );
		one( hero, s, foe, mult, sure, times, times, then, delay );
	}

	private void one( final Hero hero, final Swordsmanship s, final Char foe, final float mult, final boolean sure, final int times, final int left, final Hit then, final float delay ){
		hero.sprite.attack( foe.pos, new Callback() {
			@Override
			public void call(){
				show( hero, foe, times - left );
				s.art = true;
				boolean hit = hero.attack( foe, mult, 0, sure ? Char.INFINITE_ACCURACY : 1.5f );
				if (hit) KnightTalents.onArtHit( hero, foe );
				if (hit && then != null) then.on( foe );
				s.art = false;
				if (left > 1 && Swordsmanship.canStrike( hero, foe )) one( hero, s, foe, mult, sure, times, left - 1, then, delay );
				else done( hero, delay );
			}
		} );
	}

	//기술마다 휘두르는 모습 (effects/SwordStyleFX)
	private void show( Hero hero, Char foe, int n ){
		CharSprite e = foe.sprite;
		switch (this){
			case FRONT_CUT:   SwordStyleFX.north( hero, e, 0, 1.3f, true ); break;
			case SHOULDER:    SwordStyleFX.bash( hero, e ); break;
			case DRILL_COMBO: SwordStyleFX.north( hero, e, n % 3, 1.1f, true ); break;
			case STEP_IN:     SwordStyleFX.lunge( hero, e ); break;
			case TRIPLE_CUT:  if (n % 3 == 2) SwordStyleFX.lunge( hero, e ); else SwordStyleFX.flick( hero, e, n, false ); break;
			case WILD_DANCE:  SwordStyleFX.flick( hero, e, n, true ); break;
			case CRESCENT:    SwordStyleFX.east( hero, e, 0, 1.35f, true ); break;
			case VOID_CUT:    SwordStyleFX.voidCut( hero, e ); break;
			case RETRIBUTION: SwordStyleFX.royal( hero, e, 0, 1.3f, true, true ); break;
			case SCISSOR_CUT: SwordStyleFX.scissor( hero, e ); break;
			case EARTH_SPLIT: SwordStyleFX.heavy( hero, e, 0, 1f, true ); break;
			case WALL_BREAKER: SwordStyleFX.breaker( hero, e, foe.buff( Posture.Toppled.class ) != null ); break;
			default: break;
		}
	}

	//겨눌 만한 적: 마지막으로 노린 적이 닿으면 그 적, 아니면 가장 가까운 적
	private Char suggest( Hero hero ){
		Char last = QuickSlotButton.lastTarget;
		if (foe( last ) && last.isAlive() && com.shatteredpixel.shatteredpixeldungeon.actors.Actor.chars().contains( last ) && valid( hero, last )) return last;
		Char best = null;
		for (Mob m : Dungeon.level.mobs) if (!Char.hasProp( m, Char.Property.OBJECT ) && valid( hero, m )
				&& (best == null || Dungeon.level.distance( hero.pos, m.pos ) < Dungeon.level.distance( hero.pos, best.pos ))) best = m;
		return best;
	}

	//어깨치기: 2타일 밀쳐 내고 멍하게 만듦
	private static void shove( Hero hero, Char e ){
		if (!e.isAlive()) return;
		Buff.prolong( e, Daze.class, 3f );
		if (Char.hasProp( e, Char.Property.IMMOVABLE )) return;
		Ballistica line = new Ballistica( hero.pos, e.pos, Ballistica.STOP_TARGET );
		Ballistica t = new Ballistica( e.pos, line.path.get( Math.min( line.dist + 1, line.path.size() - 1 ) ), Ballistica.MAGIC_BOLT );
		WandOfBlastWave.throwChar( e, t, 2, false, false, hero );
	}

	//파고들 자리: 적과 맞닿은 빈 칸 중 가장 가까운 곳. 이미 붙어 있으면 제자리
	private int landing( Hero hero, Char foe ){
		if (Dungeon.level.adjacent( hero.pos, foe.pos )) return hero.pos;
		if (hero.rooted) return -1;
		int best = -1;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = foe.pos + n;
			if (!Dungeon.level.insideMap( c ) || !Dungeon.level.passable[c] || Dungeon.level.avoid[c] || Actor.findChar( c ) != null) continue;
			if (Dungeon.level.distance( hero.pos, c ) > range( hero )) continue;
			if (new Ballistica( hero.pos, c, Ballistica.PROJECTILE ).collisionPos != c) continue;
			if (best < 0 || Dungeon.level.trueDistance( hero.pos, c ) < Dungeon.level.trueDistance( hero.pos, best )) best = c;
		}
		return best;
	}

	//난무: 닿는 적들에게 무작위로 일곱 번
	private void dance( final Hero hero, final Swordsmanship s, final int left ){
		ArrayList<Char> near = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs) if (foe( m ) && hero.canAttack( m ) && !hero.isCharmedBy( m )) near.add( m );
		if (left <= 0 || near.isEmpty()){
			if (left == 7){
				s.gainMomentum( cost );
				GLog.w( Messages.get( SwordArt.class, "no_foe" ) );
				hero.next();
			} else hero.spendAndNext( hero.attackDelay() );
			return;
		}
		if (left == 7) hero.busy();
		final Char e = Random.element( near );
		hero.sprite.attack( e.pos, new Callback() {
			@Override
			public void call(){
				show( hero, e, 7 - left );
				s.art = true;
				if (hero.attack( e, 0.4f, 0, 2f )) KnightTalents.onArtHit( hero, e );
				s.art = false;
				if (hero.isAlive()) dance( hero, s, left - 1 );
			}
		} );
	}

	// ── 변경 중검술
	//적 너머로 곧게 이어지는 칸들
	private static ArrayList<Integer> beyond( Hero hero, Char foe, int len ){
		ArrayList<Integer> out = new ArrayList<>();
		Ballistica b = new Ballistica( hero.pos, foe.pos, Ballistica.WONT_STOP );
		int at = b.path.indexOf( foe.pos );
		for (int i = at + 1; at >= 0 && i <= at + len && i < b.path.size(); i++){
			int c = b.path.get( i );
			if (!Dungeon.level.insideMap( c ) || Dungeon.level.solid[c]) break;
			out.add( c );
		}
		return out;
	}

	//휘몰아치기: 크게 한 바퀴 휘둘러 닿는 적 모두를 밀쳐 냄
	private void sweep( final Hero hero, final Swordsmanship s ){
		final ArrayList<Char> near = around( hero );
		final float delay = hero.attackDelay();
		hero.busy();
		hero.sprite.attack( near.get( 0 ).pos, new Callback() {
			@Override
			public void call(){
				SwordStyleFX.sweep( hero, near );
				s.art = true;
				for (Char e : near){
					if (e.isAlive() && hero.isAlive() && hero.attack( e, 1f, 0, Char.INFINITE_ACCURACY )){
						KnightTalents.onArtHit( hero, e );
						shove( hero, e );
					}
				}
				s.art = false;
				done( hero, delay );
			}
		} );
	}

	// ── 검성의 무극검
	//몇 타일 안에 보이는 적 모두
	private static ArrayList<Char> seen( Hero hero, int range ){
		ArrayList<Char> near = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (foe( m ) && Dungeon.level.heroFOV[m.pos] && Dungeon.level.distance( hero.pos, m.pos ) <= range && !hero.isCharmedBy( m )) near.add( m );
		return near;
	}

	private static boolean saintHit( Hero hero, Swordsmanship s, Char e, float mult ){
		if (!foe( e ) || !e.isAlive() || !hero.isAlive()) return false;
		s.art = true;
		boolean hit = hero.attack( e, mult * KnightTalents.swordTruth( hero ), 0, Char.INFINITE_ACCURACY );
		s.art = false;
		if (hit) KnightTalents.onArtHit( hero, e );
		return hit;
	}

	//검막: 몸 둘레를 한 바퀴 베고, 물리 공격을 몇 번 튕겨 내는 검의 장막을 두름 (적이 없어도 씀)
	private void veil( final Hero hero, final Swordsmanship s ){
		final ArrayList<Char> near = around( hero );
		final float delay = near.isEmpty() ? 1f : hero.attackDelay();
		hero.busy();
		SaintFX.veil( hero );
		Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.9f, 0.8f );
		Callback cut = new Callback() {
			@Override
			public void call(){
				for (Char e : near) saintHit( hero, s, e, VEIL_CUT );
				s.raiseVeil( Swordsmanship.VEIL + KnightTalents.veilBonus( hero ) );
				if (near.isEmpty()) hero.sprite.idle();
				done( hero, delay );
			}
		};
		if (near.isEmpty()) hero.sprite.operate( hero.pos, cut );
		else hero.sprite.attack( near.get( 0 ).pos, cut );
	}

	//심검: 거리와 상관없이 마음으로 벰
	private void mind( final Hero hero, final Swordsmanship s, final Char foe ){
		final float delay = hero.attackDelay();
		hero.busy();
		AttackIndicator.target( foe );
		hero.sprite.gesture( foe.pos );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.6f );
		SaintFX.mind( hero, foe.sprite );
		hero.sprite.parent.add( new Delayer( SaintFX.MIND ){
			@Override
			protected void onComplete(){
				super.onComplete();
				saintHit( hero, s, foe, MIND );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.3f );
				hero.sprite.idle();
				done( hero, delay );
			}
		} );
	}

	//파공참: 하늘을 가르는 검기가 곧게 뻗어 나가며 줄 위의 적을 모두 벰
	private void rift( final Hero hero, final Swordsmanship s, final int cell ){
		final ArrayList<Integer> run = new ArrayList<>();
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.WONT_STOP );
		for (int i = 1; i < b.path.size() && i <= range( hero ); i++){
			if (Dungeon.level.solid[b.path.get( i )]) break;
			run.add( b.path.get( i ) );
		}
		final ArrayList<Char> cut = new ArrayList<>();
		for (int c : run){
			Char e = Actor.findChar( c );
			if (foe( e ) && !cut.contains( e )) cut.add( e );
		}
		final float delay = hero.attackDelay();
		hero.busy();
		hero.sprite.attack( cell, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.7f );
				float time = SaintFX.rift( hero, run );
				for (final Char e : cut){
					float at = SaintFX.reach( hero, e.pos );
					hero.sprite.parent.add( new Delayer( at ){
						@Override
						protected void onComplete(){
							super.onComplete();
							saintHit( hero, s, e, RIFT );
						}
					} );
				}
				hero.sprite.parent.add( new Delayer( time ){
					@Override
					protected void onComplete(){
						super.onComplete();
						done( hero, delay );
					}
				} );
			}
		} );
	}

	//만검귀종: 하늘에 떠오른 수많은 검이 보이는 적마다 세 번씩 내리꽂힘
	private void myriad( final Hero hero, final Swordsmanship s ){
		final ArrayList<Char> all = seen( hero, MYRIAD_RANGE );
		final float delay = hero.attackDelay();
		hero.busy();
		hero.sprite.gesture( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.9f );
		SaintFX.myriad( hero, all, MYRIAD_HITS );
		for (int n = 0; n < MYRIAD_HITS; n++){
			final int wave = n;
			hero.sprite.parent.add( new Delayer( SaintFX.MYRIAD + SaintFX.WAVE * n ){
				@Override
				protected void onComplete(){
					super.onComplete();
					PixelScene.shake( 1, 0.2f );
					Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.9f, 1f + 0.12f * wave );
					for (Char e : all) saintHit( hero, s, e, MYRIAD );
					if (wave < MYRIAD_HITS - 1) return;
					int sh = Math.min( myriadShield( hero ) * all.size(), hero.HT / 3 );
					if (sh > 0 && hero.isAlive()){
						Buff.affect( hero, Barrier.class ).incShield( sh );
						hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( sh ), FloatingText.SHIELDING );
					}
					hero.sprite.idle();
					done( hero, delay );
				}
			} );
		}
	}

	// ── 서부 쌍검술
	//반대쪽 손으로 이어서 한 번 (한 손만 들었으면 같은 무기로). 그 손이 닿지 않는 적은 치지 않음
	private static boolean other( Hero hero, Swordsmanship s, Char e, float mult ){
		hero.belongings.offhand = !hero.belongings.offhand;
		boolean hit = Swordsmanship.canStrike( hero, e ) && hero.attack( e, mult, 0, Char.INFINITE_ACCURACY );
		if (hit) KnightTalents.onArtHit( hero, e );
		s.syncHand();
		return hit;
	}

	private static ArrayList<Char> around( Hero hero ){
		ArrayList<Char> near = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs) if (foe( m ) && hero.canAttack( m ) && !hero.isCharmedBy( m )) near.add( m );
		return near;
	}

	private static Ballistica flight( Hero hero, Char foe ){
		return new Ballistica( hero.pos, foe.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
	}

	//칼날 던지기: 왼손의 무기를 던져 길 위의 적을 모두 벰. 무기는 손으로 돌아오고, 특성이 있으면 돌아오며 한 번 더 벰
	private void hurl( final Hero hero, final Swordsmanship s, final Char foe ){
		final boolean left = s.twin();
		final Ballistica b = flight( hero, foe );
		final ArrayList<Char> cut = new ArrayList<>();
		final ArrayList<PointF> at = new ArrayList<>();
		for (int c : b.subPath( 1, b.dist )){
			Char e = Actor.findChar( c );
			if (!foe( e )) continue;
			cut.add( e );
			at.add( e.sprite.center() );
		}
		hero.belongings.offhand = left;
		final float delay = hero.attackDelay();
		hero.busy();
		AttackIndicator.target( foe );
		hero.sprite.zap( foe.pos );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.8f );
		SwordStyleFX.hurl( hero, left, foe.sprite.center(), at, new SwordStyleFX.Flight(){
			@Override
			public void pass( int n, boolean back ){
				Char e = cut.get( n );
				float mult = back ? KnightTalents.returning( hero ) : 1f;
				if (mult <= 0 || !e.isAlive() || !hero.isAlive()) return;
				hero.belongings.offhand = left;
				s.art = true;
				if (hero.attack( e, mult, 0, Char.INFINITE_ACCURACY )) KnightTalents.onArtHit( hero, e );
				s.art = false;
			}
			@Override
			public void caught(){
				s.syncHand();
				hero.sprite.idle();
				if (hero.isAlive()) done( hero, delay );
			}
		} );
	}

	//회오리 베기: 몸을 돌리며 닿는 적 모두를 양손으로 한 번씩
	private void whirl( final Hero hero, final Swordsmanship s ){
		final ArrayList<Char> near = around( hero );
		final float delay = hero.attackDelay();
		hero.busy();
		hero.sprite.attack( near.get( 0 ).pos, new Callback() {
			@Override
			public void call(){
				SwordStyleFX.whirl( hero, near );
				s.art = true;
				for (Char e : near){
					if (e.isAlive() && hero.attack( e, 1.2f, 0, 1.5f )) KnightTalents.onArtHit( hero, e );
					if (e.isAlive() && hero.isAlive()) other( hero, s, e, 1.2f );
				}
				s.art = false;
				done( hero, delay );
			}
		} );
	}

	//일섬: 곧은 길을 가르며 지나감
	private void flash( final Hero hero, final Swordsmanship s, final int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID | Ballistica.STOP_TARGET );
		final ArrayList<Char> cut = new ArrayList<>();
		for (int c : b.subPath( 1, b.dist )){
			Char e = Actor.findChar( c );
			if (foe( e )) cut.add( e );
		}
		hero.busy();
		final PointF from = hero.sprite.center();
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.4f );
		hero.sprite.jump( hero.pos, cell, 0, 0.14f, new Callback() {
			@Override
			public void call(){
				hero.move( cell, false );
				Dungeon.level.occupyCell( hero );
				int charge = s.peekIai();
				SwordStyleFX.dash( hero, from, hero.sprite.center() );
				int n = 0;
				s.art = true;
				for (Char e : cut){
					SwordStyleFX.opened( e.sprite, SheetFX.angle( from, hero.sprite.center() ) + (n % 2 == 0 ? 38 : -38), 0.1f + 0.05f * n++ );
					s.setIai( charge );        //지나온 적 모두에게 거합이 실림
					if (hero.attack( e, 1.2f, 0, Char.INFINITE_ACCURACY )) KnightTalents.onArtHit( hero, e );
				}
				s.art = false;
				if (!cut.isEmpty()) s.settleIai( hero );
				Dungeon.observe();
				GameScene.updateFog();
				hero.spendAndNext( hero.attackDelay() );
			}
		} );
	}
}
