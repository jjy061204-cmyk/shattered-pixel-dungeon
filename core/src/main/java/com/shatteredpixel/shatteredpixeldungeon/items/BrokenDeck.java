/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터의 망가진 카드덱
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.CardFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

//망가진 카드덱 (어나더 마스터 전용 특수 아이템, 유물이 아님)
//"마스터는 오래전 운명을 져버렸다." — 도박사의 카드덱이 금 가고 찢어진 것.
// - 충전 5칸, 30턴마다 1칸. 1칸을 써서 메이저 아르카나 한 장을 적에게 던짐
// - 효과(피해·상태 이상 지속 시간)는 도박사의 카드덱의 절반, 자기 자신에게는 쓸 수 없고 강화되지 않음
// - 마스터 특성(금 간 아르카나·다시 섞기)으로 효과·충전이 늘어남
public class BrokenDeck extends Item {

	public static final String AC_DRAW = "DRAW";
	public static final int BASE_CAP = 5;
	public static final float TURNS_PER_CHARGE = 30f;
	public static final float EFFECT = 0.5f;

	public int charge = BASE_CAP;
	public float partialCharge = 0;

	//카드 효과를 빌려 쓰는 안쪽의 카드덱 (피해 출처로도 쓰임)
	private final GamblerDeck inner = new GamblerDeck();

	{
		image = ItemSpriteSheet.BROKEN_DECK;
		defaultAction = AC_DRAW;
		usesTargeting = true;
		unique = true;
		bones = false;
	}

	public int chargeCap(){
		return BASE_CAP + MasterTalents.extraDeckCharges( Dungeon.hero );
	}

	public float effect(){
		return EFFECT * MasterTalents.deckEffectMult( Dungeon.hero );
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_DRAW );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_DRAW )) return;
		if (hero.buff( MagicImmune.class ) != null) return;
		if (charge < 1){
			GLog.i( Messages.get( this, "no_charge" ) );
			return;
		}
		curUser = hero;
		curItem = this;
		GameScene.selectCell( thrower );
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		return new Ballistica( user.pos, dst, Ballistica.PROJECTILE ).collisionPos;
	}

	private final CellSelector.Listener thrower = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer cell ) {
			if (cell == null) return;
			final Hero hero = Dungeon.hero;
			if (charge < 1) return;
			if (cell == hero.pos){
				//자기 자신에게는 쓸 수 없음
				GLog.w( Messages.get( BrokenDeck.class, "no_self" ) );
				return;
			}
			final GamblerDeck.Card card = Random.element( GamblerDeck.Card.values() );
			charge--;
			final float mult = effect();
			Invisibility.dispel();
			Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.1f );
			final Ballistica path = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
			final int dest = path.collisionPos;
			hero.sprite.zap( dest );
			hero.busy();
			hero.sprite.showStatus( 0xB89878, card.title() );
			final MissileSprite missile = (MissileSprite) hero.sprite.parent.recycle( MissileSprite.class );
			missile.reset( hero.sprite, dest, new GamblerDeck.ThrownCard(), new Callback() {
				@Override
				public void call() {
					Char target = Actor.findChar( dest );
					PointF at = (target != null && target.sprite != null) ? target.sprite.center()
							: DungeonTilemap.raisedTileCenterToWorld( dest );
					CardFX.onHit( hero.sprite.parent, at, 0xB89878, false );
					if (target != null && target != hero){
						inner.enemyCard( hero, target, card, path, mult );
					} else {
						CellEmitter.get( dest ).burst( Speck.factory( Speck.LIGHT ), 2 );
					}
					updateQuickslot();
					hero.spendAndNext( 1f );
				}
			} );
			CardFX.onThrow( hero.sprite, missile, 0xB89878 );
		}

		@Override
		public String prompt() {
			return Messages.get( BrokenDeck.class, "prompt" );
		}
	};

	@Override
	public String status() {
		return charge + "/" + chargeCap();
	}

	@Override
	public String desc() {
		String d = Messages.get( this, "desc" );
		Hero h = Dungeon.hero;
		if (h != null){
			d += "\n\n" + Messages.get( this, "stats", Math.round( effect() * 100 ), chargeCap(),
					Math.round( TURNS_PER_CHARGE ) );
		}
		return d;
	}

	@Override
	public int value() {
		return 0;
	}

	//마스터가 지닌 망가진 카드덱을 천천히 채움 (영웅에게 붙는 버프)
	public static class Recharge extends Buff {

		{
			revivePersists = true;
		}

		@Override
		public boolean act() {
			if (target instanceof Hero && target.buff( MagicImmune.class ) == null && Regeneration.regenOn()){
				for (BrokenDeck d : ((Hero) target).belongings.getAllItems( BrokenDeck.class )){
					int cap = d.chargeCap();
					if (d.charge < cap){
						d.partialCharge += 1f / TURNS_PER_CHARGE;
						while (d.partialCharge >= 1f && d.charge < cap){
							d.partialCharge--;
							d.charge++;
						}
						if (d.charge >= cap) d.partialCharge = 0;
						d.updateQuickslot();
					}
				}
			}
			spend( TICK );
			return true;
		}
	}

	private static final String CHARGE = "charge";
	private static final String PARTIAL = "partial";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CHARGE, charge );
		bundle.put( PARTIAL, partialCharge );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		charge = bundle.getInt( CHARGE );
		partialCharge = bundle.getFloat( PARTIAL );
	}
}
