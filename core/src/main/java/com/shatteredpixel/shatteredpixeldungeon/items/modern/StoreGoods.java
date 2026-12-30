/*
 * Shattered Pixel Dungeon 모드: 편의점 생활용품 (12-28)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArtifactRecharge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BlobImmunity;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfFeatherFall;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.FoodSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//편의점의 '생활용품' 칸에 놓이는 것들
public class StoreGoods {

	//물티슈: 산성 점액을 닦고 눈을 씻음
	public static class WetTissue extends ModernConsumable {
		{ image = FoodSheet.WET_TISSUE; }

		@Override
		protected void apply( Hero hero ){
			Buff.detach( hero, Ooze.class );
			Buff.detach( hero, Blindness.class );
			Dungeon.observe();
			GameScene.updateFog();
		}

		@Override
		protected String useSound(){ return Assets.Sounds.WATER; }

		@Override
		public int value(){ return 7 * quantity; }
	}

	//방진 마스크: 한동안 해로운 기체를 막음
	public static class DustMask extends ModernConsumable {
		{ image = FoodSheet.DUST_MASK; }

		@Override
		protected void apply( Hero hero ){
			Buff.prolong( hero, BlobImmunity.class, 30f );
		}

		@Override
		public int value(){ return 16 * quantity; }
	}

	//건전지: 마법 막대와 유물을 잠시 충전
	public static class Battery extends ModernConsumable {
		{ image = FoodSheet.BATTERY; }

		@Override
		protected void apply( Hero hero ){
			Buff.prolong( hero, Recharging.class, 8f );
			Buff.affect( hero, ArtifactRecharge.class ).set( 8f );
		}

		@Override
		protected String useSound(){ return Assets.Sounds.CHARGEUP; }

		@Override
		public int value(){ return 24 * quantity; }
	}

	//라이터: 바로 옆 칸에 불을 붙임
	public static class Lighter extends ModernConsumable {
		{ image = FoodSheet.LIGHTER; }

		@Override
		public void execute( Hero hero, String action ){
			if (action.equals( AC_USE )){
				curUser = hero;
				curItem = this;
				GameScene.selectCell( spot );
			} else {
				super.execute( hero, action );
			}
		}

		private final CellSelector.Listener spot = new CellSelector.Listener(){
			@Override
			public void onSelect( Integer cell ){
				if (cell == null) return;
				if (cell == curUser.pos || Dungeon.level.distance( curUser.pos, cell ) > 1 || Dungeon.level.solid[cell] && !Dungeon.level.flamable[cell]){
					GLog.w( Messages.get( Lighter.class, "bad_spot" ) );
					return;
				}
				detach( curUser.belongings.backpack );
				Sample.INSTANCE.play( Assets.Sounds.BURNING );
				curUser.sprite.operate( cell );
				curUser.busy();
				GameScene.add( Blob.seed( cell, 2, Fire.class ) );
				GLog.i( Messages.get( Lighter.class, "use_msg" ) );
				Catalog.countUse( Lighter.class );
				curUser.spendAndNext( TIME_TO_USE );
			}

			@Override
			public String prompt(){
				return Messages.get( Lighter.class, "prompt" );
			}
		};

		@Override
		protected void apply( Hero hero ){ }

		@Override
		public int value(){ return 8 * quantity; }
	}

	//비닐우산: 펼쳐 들고 있으면 구덩이로 뛰어내려도 다치지 않음
	public static class VinylUmbrella extends ModernConsumable {
		{ image = FoodSheet.VINYL_UMBRELLA; }

		@Override
		protected void apply( Hero hero ){
			Buff.append( hero, ElixirOfFeatherFall.FeatherBuff.class, 30f );
		}

		@Override
		protected String useSound(){ return Assets.Sounds.MISS; }

		@Override
		public int value(){ return 14 * quantity; }
	}

	//일회용 카메라: 플래시가 터지며 보이는 적이 눈이 멂
	public static class DisposableCamera extends ModernConsumable {
		{ image = FoodSheet.DISPOSABLE_CAMERA; }

		@Override
		protected void apply( Hero hero ){
			GameScene.flash( 0x80FFFFFF );
			for (Mob mob : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (mob.alignment == Char.Alignment.ENEMY && Dungeon.level.heroFOV[mob.pos]){
					Buff.prolong( mob, Blindness.class, 5f );
				}
			}
		}

		@Override
		protected String useSound(){ return Assets.Sounds.BLAST; }

		@Override
		public int value(){ return 18 * quantity; }
	}

	//즉석 복권: 산 곳의 물가에 맞춰 당첨금이 정해짐 (돌려받는 값의 평균은 산 값의 90%)
	public static class ScratchTicket extends ModernConsumable {

		private static final int[]   PRIZE  = { 0, 1, 2, 4, 10, 50 };      //산 값의 몇 배
		private static final float[] CHANCE = { 52, 28, 14, 5, 0.9f, 0.1f };

		//산 층의 물가 (아직 사지 않았으면 0)
		private int tier = 0;

		{ image = FoodSheet.SCRATCH_TICKET; }

		private static int now(){ return Dungeon.depth / 5 + 1; }

		@Override
		public boolean doPickUp( Hero hero, int pos ){
			if (tier == 0) tier = now();
			return super.doPickUp( hero, pos );
		}

		@Override
		public boolean isSimilar( Item item ){
			return super.isSimilar( item ) && ((ScratchTicket) item).tier == tier;
		}

		@Override
		protected void apply( Hero hero ){
			int k = Random.chances( CHANCE );
			int won = PRIZE[k] * 4 * ModernCoin.rate( tier == 0 ? now() : tier );
			if (won <= 0){
				GLog.i( Messages.get( this, "lose_" + Random.Int( 3 ) ) );
			} else {
				ModernCoin.give( won );
				if (k >= 4) GLog.p( Messages.get( this, "jackpot", won ) );
				else GLog.p( Messages.get( this, "win", won ) );
				Sample.INSTANCE.play( Assets.Sounds.GOLD );
			}
		}

		@Override
		protected String useSound(){ return Assets.Sounds.TRAMPLE; }

		@Override
		public int value(){ return 4 * quantity; }

		private static final String TIER = "tier";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( TIER, tier );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			tier = bundle.getInt( TIER );
		}
	}
}
