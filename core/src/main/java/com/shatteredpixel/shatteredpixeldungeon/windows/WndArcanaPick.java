/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.items.platinum.ArcanaCard;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;

//1회용 아르카나 카드: 쓸 카드를 고르는 창 (누르면 그 카드의 효과를 보여 주고 쓸지 물음)
public class WndArcanaPick extends Window {

	private static final int WIDTH = 130;

	public WndArcanaPick( final ArcanaCard item ){
		super();
		int height = (int) Math.min( 200, PixelScene.uiCamera.height * 0.8f );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.get( this, "title" ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (WIDTH - title.width()) / 2f, 2 );
		add( title );

		ScrollingListPane list = new ScrollingListPane();
		add( list );
		for (final GamblerDeck.Card c : GamblerDeck.Card.values()){
			if (c == GamblerDeck.Card.JOKER) continue;
			ScrollingListPane.ListItem li = new ScrollingListPane.ListItem(
					new ItemSprite( ItemSpriteSheet.ARCANA_CARD ), null, c.title() ){
				@Override
				public boolean onClick( float x, float y ) {
					if (!inside( x, y )) return false;
					String body = Messages.get( WndArcanaPick.class, "card_desc", c.enemyDesc(), c.selfDesc() );
					com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show( new WndOptions( new ItemSprite( ItemSpriteSheet.ARCANA_CARD ),
							c.title(), body, Messages.get( WndArcanaPick.class, "use" ), Messages.get( WndArcanaPick.class, "back" ) ){
						@Override
						protected void onSelect( int index ) {
							if (index == 0){
								WndArcanaPick.this.hide();
								item.chosen( c );
							}
						}
					} );
					return true;
				}
			};
			li.hardlight( c.color() );
			list.addItem( li );
		}
		float top = title.bottom() + 3;
		resize( WIDTH, height );
		list.setRect( 0, top, WIDTH, height - top );
	}
}
