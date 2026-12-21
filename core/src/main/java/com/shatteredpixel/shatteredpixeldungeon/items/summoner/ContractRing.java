/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 계약 반지: 어나더 테이머 '소환사'의 전용 유물
 *  - 계약: 아무 주문서나 바치면 장수만큼 계약이 쌓이고, 5장마다 소환 주문서 한 장 (남는 장수는 다음으로 이어짐)
 *  - 끼고 소환하면 경험이 쌓여 강화(최대 +5) — 강화마다 높은 별 소환수가 나올 확률이 오름 (Summoning.odds)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.ScrollHolder;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class ContractRing extends Artifact {

	public static final String AC_CONTRACT = "CONTRACT";
	public static final int PER_SCROLL = 5;

	{
		image = ItemSpriteSheet.CONTRACT_RING;
		levelCap = 5;
		chargeCap = PER_SCROLL;      //charge = 쌓인 계약(주문서 장수) → 가방 칸에 'N/5'
		charge = 0;
		unique = true;
		bones = false;
		defaultAction = AC_CONTRACT;
	}

	public static ContractRing equipped( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		return hero.belongings.artifact instanceof ContractRing ? (ContractRing) hero.belongings.artifact
				: hero.belongings.misc instanceof ContractRing ? (ContractRing) hero.belongings.misc : null;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_CONTRACT );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_CONTRACT )){
			GameScene.selectItem( selector );
		}
	}

	private final WndBag.ItemSelector selector = new WndBag.ItemSelector(){
		@Override
		public String textPrompt(){
			return Messages.get( ContractRing.class, "prompt", charge, PER_SCROLL );
		}
		@Override
		public Class<? extends Bag> preferredBag(){
			return ScrollHolder.class;
		}
		@Override
		public boolean itemSelectable( Item item ){
			return item instanceof Scroll;
		}
		@Override
		public void onSelect( final Item item ){
			if (!(item instanceof Scroll)) return;
			final int n = item.quantity();
			final int made = (charge + n) / PER_SCROLL;
			GameScene.show( new WndOptions( Messages.titleCase( name() ),
					Messages.get( ContractRing.class, "confirm", Messages.titleCase( item.name() ), n, made, (charge + n) % PER_SCROLL, PER_SCROLL ),
					Messages.get( ContractRing.class, "confirm_yes" ), Messages.get( ContractRing.class, "confirm_no" ) ){
				@Override
				protected void onSelect( int index ){
					if (index == 0) offer( Dungeon.hero, item );
				}
			} );
		}
	};

	private void offer( Hero hero, Item item ){
		if (!(item instanceof Scroll) || item.quantity() <= 0 || !hero.belongings.backpack.contains( item )) return;
		int n = item.quantity();
		item.detachAll( hero.belongings.backpack );
		charge += n;
		int made = 0;
		while (charge >= PER_SCROLL){
			charge -= PER_SCROLL;
			made++;
		}
		if (made > 0){
			SummonScroll s = new SummonScroll();
			s.quantity( made );
			if (!s.collect( hero.belongings.backpack )) Dungeon.level.drop( s, hero.pos ).sprite.drop();
			GLog.p( Messages.get( ContractRing.class, "made", made ) );
			Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 1.1f );
		} else {
			GLog.i( Messages.get( ContractRing.class, "stored", charge, PER_SCROLL ) );
			Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.4f );
		}
		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//끼고 소환하면 경험이 쌓임: 다음 강화까지 (2 + 강화 수치)번
	public void onSummon( Hero hero ){
		if (level() >= levelCap) return;
		exp++;
		if (exp >= 2 + level()){
			exp = 0;
			upgrade();
			GLog.p( Messages.get( ContractRing.class, "levelup", level() ) );
			if (hero.sprite != null) hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), 8 );
		}
		updateQuickslot();
	}

	@Override
	public String desc(){
		float[] o = Summoning.odds( level() );
		String d = Messages.get( this, "desc", PER_SCROLL, charge, PER_SCROLL );
		d += "\n\n" + Messages.get( this, "odds", level(), fmt( o[0] ), fmt( o[1] ), fmt( o[2] ), fmt( o[3] ), fmt( o[4] ) );
		if (level() < levelCap) d += "\n" + Messages.get( this, "next", 2 + level() - exp );
		return d;
	}

	private static String fmt( float v ){
		return (Math.abs( v - Math.round( v ) ) < 0.05f) ? Integer.toString( Math.round( v ) ) : String.format( java.util.Locale.ROOT, "%.1f", v );
	}

	@Override
	public String status(){
		return Messages.format( "%d/%d", charge, PER_SCROLL );
	}

	//끼고 있다는 표시만 하는 버프 (원작 유물처럼 끼면 붙음)
	@Override
	protected ArtifactBuff passiveBuff(){
		return new Pact();
	}

	public class Pact extends ArtifactBuff {
	}

	@Override
	public Item random(){
		return this;
	}

	@Override
	public int value(){
		return 0;
	}

	@Override
	public boolean isIdentified(){
		return true;
	}
}
