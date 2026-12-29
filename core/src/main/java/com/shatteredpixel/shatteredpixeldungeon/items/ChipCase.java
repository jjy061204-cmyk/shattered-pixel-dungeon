/*
 * Shattered Pixel Dungeon 모드: 마스터의 전직 '칩 슈터'의 칩 케이스 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.CardFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndChips;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

//칩 케이스: 뽑기에 쓰는 행운 칩을 카드 대신 씀. 한 번에 칩 1개·1턴
// - 적을 고르면 칩을 쏨(빗나가지 않음), 자기 자신을 고르면 그 칩의 버프
// - 칩 색은 여섯 가지(무작위). 다음에 나갈 칩이 아이콘에 미리 보이므로 쏠지 자신에게 쓸지 고를 수 있음
// - 충전도 강화도 없음 — 힘은 영웅 레벨을 따르고, 밑천은 적을 쓰러뜨려 얻는 칩
public class ChipCase extends Item {

	public static final String AC_SHOOT = "SHOOT";
	public static final String AC_CHIPS = "CHIPS";
	public static final int WELCOME = 10;

	//나올 비중(합 100)·빛깔·피해 배율
	public enum Chip {
		WHITE( 25, 0xF0EEF8, 1f ), RED( 22, 0xFF5A50, 1.3f ), BLUE( 18, 0x5AA0FF, 1f ),
		GREEN( 17, 0x5AD070, 1f ), BLACK( 12, 0xA890C8, 1.7f ), GOLD( 6, 0xFFD040, 2f );

		public final int weight, color;
		public final float power;

		Chip( int weight, int color, float power ){
			this.weight = weight;
			this.color = color;
			this.power = power;
		}
		public String title(){ return Messages.get( ChipCase.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }
		public String enemyDesc(){ return Messages.get( ChipCase.class, name().toLowerCase( java.util.Locale.ENGLISH ) + "_enemy" ); }
		public String selfDesc(){ return Messages.get( ChipCase.class, name().toLowerCase( java.util.Locale.ENGLISH ) + "_self" ); }

		public static Chip roll(){
			int r = Random.Int( 100 );
			for (Chip c : values()){
				r -= c.weight;
				if (r < 0) return c;
			}
			return WHITE;
		}
	}

	//날아가는 칩 그림
	public static class ShotChip extends Item {
		public ShotChip(){}
		public ShotChip( Chip c ){ image = ItemSpriteSheet.SHOT_CHIP + c.ordinal(); }
	}

	private Chip next;

	{
		defaultAction = AC_SHOOT;
		usesTargeting = true;
		unique = true;
		bones = false;
		load( Chip.roll() );
	}

	private void load( Chip c ){
		next = c;
		image = ItemSpriteSheet.CHIP_CASE + c.ordinal();
	}

	public Chip next(){ return next; }

	//전직하는 순간: 케이스와 칩 10개. 빈 퀵슬롯이 있으면 바로 놓음
	public static void grant( Hero hero ){
		LuckyChips lc = Buff.affect( hero, LuckyChips.class );
		if (hero.belongings.getItem( ChipCase.class ) == null){
			ChipCase c = new ChipCase();
			c.identify();
			if (c.collect( hero.belongings.backpack )){
				for (int i = 0; i < com.shatteredpixel.shatteredpixeldungeon.QuickSlot.SIZE; i++){
					if (Dungeon.quickslot.getItem( i ) == null){
						Dungeon.quickslot.setSlot( i, c );
						break;
					}
				}
			} else {
				Dungeon.level.drop( c, hero.pos ).sprite.drop();
			}
		}
		lc.gain( WELCOME );
		updateQuickslot();
	}

	private static LuckyChips chips( Hero hero ){
		return hero == null ? null : hero.buff( LuckyChips.class );
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		//버리면 다시 얻을 수 없으므로 버리기·던지기는 뺌
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_SHOOT );
		actions.add( AC_CHIPS );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_CHIPS )){
			GameScene.show( new WndChips( this ) );
			return;
		}
		if (!action.equals( AC_SHOOT )) return;
		if (hero.subClass != HeroSubClass.CHIP_SHOOTER){
			GLog.i( Messages.get( this, "not_shooter" ) );
			return;
		}
		LuckyChips lc = chips( hero );
		if (lc == null || lc.chips < 1){
			GLog.w( Messages.get( this, "no_chips" ) );
			return;
		}
		curUser = hero;
		curItem = this;
		GameScene.selectCell( shooter );
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		if (dst == user.pos) return dst;
		return new Ballistica( user.pos, dst, Ballistica.PROJECTILE ).collisionPos;
	}

	//칩 피해: 영웅 레벨에 비례 (12레벨 10~24, 30레벨 23~51) x 칩의 배율. 갑옷에 막히지 않음
	public static int minDamage( Hero hero ){ return 2 + hero.lvl * 7 / 10; }
	public static int maxDamage( Hero hero ){ return 6 + hero.lvl * 3 / 2; }

	private final CellSelector.Listener shooter = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer cell ) {
			if (cell == null) return;
			Hero hero = Dungeon.hero;
			LuckyChips lc = chips( hero );
			if (lc == null || lc.chips < 1) return;
			Chip chip = next;
			lc.spendChip();
			load( Chip.roll() );
			updateQuickslot();
			Invisibility.dispel();
			if (cell == hero.pos) useOnSelf( hero, chip );
			else shoot( hero, chip, cell );
		}

		@Override
		public String prompt() {
			return Messages.get( ChipCase.class, "prompt", next.title() );
		}
	};

	// ── 적에게 ──

	private void shoot( final Hero hero, final Chip chip, int cell ){
		final Ballistica path = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
		final int dest = path.collisionPos;
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.5f );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.5f, 1.6f );
		hero.busy();
		hero.sprite.zap( dest );
		final MissileSprite missile = (MissileSprite) hero.sprite.parent.recycle( MissileSprite.class );
		missile.reset( hero.sprite, dest, new ShotChip( chip ), new Callback() {
			@Override
			public void call() {
				Char t = Actor.findChar( dest );
				PointF at = t != null && t.sprite != null ? t.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( dest );
				CardFX.onChip( hero.sprite.parent, at, chip.color, t != null && (chip == Chip.GOLD || chip == Chip.BLACK) );
				if (t == null || t == hero){
					finish( hero );
					return;
				}
				hit( hero, t, chip, path );
			}
		} );
		CardFX.streak( missile, chip.color );
	}

	private void hit( final Hero hero, final Char t, final Chip chip, Ballistica path ){
		final int pos = t.pos;
		int dmg = Math.max( 1, Math.round( Random.NormalIntRange( minDamage( hero ), maxDamage( hero ) ) * chip.power ) );
		boolean wasAlive = t.isAlive();
		t.damage( dmg, this );
		if (t.sprite != null) t.sprite.flash();
		switch (chip){
			case WHITE:   //2칸 밀쳐 냄
				if (t.isAlive()){
					Ballistica push = new Ballistica( t.pos, path.path.get( Math.min( path.dist + 2, path.path.size() - 1 ) ), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( t, push, 2, true, true, this );
				}
				break;
			case RED:
				if (t.isAlive()) Buff.affect( t, Burning.class ).reignite( t );
				break;
			case BLUE:
				if (t.isAlive()) Buff.prolong( t, Chill.class, 5f );
				break;
			case GREEN:
				if (t.isAlive()) Buff.affect( t, Poison.class ).set( 5 + hero.lvl / 3f );
				break;
			case BLACK:
				if (t.isAlive()) Buff.prolong( t, Vulnerable.class, 8f );
				break;
			case GOLD:    //둘레 1칸의 적에게 절반, 금화를 떨어뜨림
				for (int n : PathFinder.NEIGHBOURS8){
					Char o = Actor.findChar( pos + n );
					if (foe( hero, o )) o.damage( Math.max( 1, dmg / 2 ), this );
				}
				Dungeon.level.drop( new Gold( 10 + 3 * Dungeon.depth ), pos ).sprite.drop();
				break;
		}
		change( hero, t, wasAlive );

		//도탄
		float rico = MasterTalents.ricochet( hero );
		final Char other = rico > 0 ? nearest( hero, t, pos ) : null;
		if (other == null){
			finish( hero );
			return;
		}
		final int rdmg = Math.max( 1, Math.round( dmg * rico ) );
		final MissileSprite m = (MissileSprite) hero.sprite.parent.recycle( MissileSprite.class );
		m.reset( pos, other.pos, new ShotChip( chip ), new Callback() {
			@Override
			public void call() {
				if (other.isAlive()){
					if (other.sprite != null) CardFX.onChip( hero.sprite.parent, other.sprite.center(), chip.color, false );
					other.damage( rdmg, ChipCase.this );
					if (other.sprite != null) other.sprite.flash();
					change( hero, other, true );
				}
				finish( hero );
			}
		} );
		CardFX.streak( m, chip.color );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.5f, 1.9f );
	}

	private static boolean foe( Hero hero, Char o ){
		return o != null && o != hero && o.isAlive() && o.alignment == Char.Alignment.ENEMY;
	}

	//도탄이 튀어 갈 적: 맞은 자리에서 2칸 안, 막히지 않은 곳의 가장 가까운 적
	private static Char nearest( Hero hero, Char not, int from ){
		Char best = null;
		for (Char o : Actor.chars()){
			if (o == not || !foe( hero, o ) || !Dungeon.level.heroFOV[o.pos]) continue;
			int d = Dungeon.level.distance( from, o.pos );
			if (d > 2 || new Ballistica( from, o.pos, Ballistica.MAGIC_BOLT ).collisionPos != o.pos) continue;
			if (best == null || d < Dungeon.level.distance( from, best.pos )) best = o;
		}
		return best;
	}

	//거스름돈: 칩으로 쓰러뜨리면 칩을 돌려받음 (칩 하나로 여럿을 쓰러뜨리면 저마다 셈)
	private static void change( Hero hero, Char t, boolean wasAlive ){
		if (!wasAlive || t.isAlive() || t.alignment != Char.Alignment.ENEMY) return;
		LuckyChips lc = chips( hero );
		if (lc != null && Random.Float() < MasterTalents.changeChance( hero )) lc.gain( 1 );
	}

	private void finish( Hero hero ){
		updateQuickslot();
		hero.spendAndNext( 1f );
	}

	// ── 자신에게 ──

	private void useOnSelf( Hero hero, Chip chip ){
		hero.busy();
		hero.sprite.operate( hero.pos );
		hero.sprite.showStatus( chip.color, chip.title() );
		CardFX.onChipSelf( hero.sprite, new ShotChip( chip ).image(), chip.color );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.3f );
		float m = MasterTalents.selfChipMult( hero );
		boolean gold = chip == Chip.GOLD;
		float turns = (gold ? 10f : 15f) * m;
		if (gold || chip == Chip.WHITE){
			int sh = Math.max( 1, Math.round( hero.HT * 0.15f * m ) );
			Buff.affect( hero, Barrier.class ).setShield( sh );
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( sh ), FloatingText.SHIELDING );
		}
		if (gold || chip == Chip.RED)   Buff.affect( hero, ChipBoon.Red.class ).refill( turns );
		if (gold || chip == Chip.BLUE)  Buff.affect( hero, ChipBoon.Blue.class ).refill( turns );
		if (gold || chip == Chip.GREEN) Buff.affect( hero, ChipBoon.Green.class ).refill( turns );
		if (gold || chip == Chip.BLACK) Buff.affect( hero, ChipBoon.Black.class ).refill( turns );
		hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 4 );
		finish( hero );
	}

	// ── 보이는 것 ──

	//퀵슬롯 숫자는 지금 가진 칩
	@Override
	public String status() {
		LuckyChips lc = chips( Dungeon.hero );
		return lc == null ? null : Integer.toString( lc.chips );
	}

	@Override
	public String desc() {
		String d = Messages.get( this, "desc" );
		Hero h = Dungeon.hero;
		if (h != null){
			d += "\n\n" + Messages.get( this, "stats", minDamage( h ), maxDamage( h ) );
			d += "\n\n" + Messages.get( this, "next", next.title(), next.enemyDesc(), next.selfDesc() );
		}
		return d;
	}

	@Override
	public int value() { return 0; }

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "next_chip", next );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		if (bundle.contains( "next_chip" )) load( bundle.getEnum( "next_chip", Chip.class ) );
	}
}
