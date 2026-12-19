/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndArcanaPick;

import java.util.ArrayList;

//1회용 아르카나 카드: 메이저 아르카나 22장 가운데 원하는 카드를 골라 적에게 던지거나 자신에게 씀 (조커 제외)
//카드 위력은 가진 도박사의 카드덱을 따르고, 덱이 없으면 기본 덱 위력
public class ArcanaCard extends Item {

	public static final String AC_PLAY = "PLAY";

	{
		image = ItemSpriteSheet.ARCANA_CARD;
		stackable = true;
		defaultAction = AC_PLAY;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_PLAY );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		if (action.equals( AC_PLAY )) return Messages.get( this, "ac_play" );
		return super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_PLAY )){
			if (hero.buff( MagicImmune.class ) != null){
				GLog.w( Messages.get( this, "no_magic" ) );
				return;
			}
			GameScene.show( new WndArcanaPick( this ) );
		}
	}

	//창에서 카드를 고르면 부름
	public void chosen( final GamblerDeck.Card card ){
		final Hero hero = Dungeon.hero;
		GameScene.selectCell( new CellSelector.Listener() {
			@Override
			public void onSelect( Integer cell ) {
				if (cell == null || !isIn( hero )) return;
				detach( hero.belongings.backpack );
				GamblerDeck deck = hero.belongings.getItem( GamblerDeck.class );
				if (deck == null) deck = new GamblerDeck();
				deck.playChosen( hero, card, cell );
			}
			@Override
			public String prompt() {
				return Messages.get( ArcanaCard.class, "prompt", card.title() );
			}
		} );
	}

	private boolean isIn( Hero hero ){
		return hero.belongings.backpack.contains( this ) || hero.belongings.getAllItems( ArcanaCard.class ).contains( this );
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 25 * quantity; }
}
