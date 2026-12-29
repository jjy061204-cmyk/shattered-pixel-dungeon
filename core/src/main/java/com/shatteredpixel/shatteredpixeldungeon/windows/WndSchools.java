/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 학파 고르기 창 (12-25): 마법서를 읽으면 뜸. 학파 하나를 누르면 설명, 확인하면 전직
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;

public class WndSchools extends Window {

	private static final int WIDTH = 124, BTN_H = 20, GAP = 2;

	//source: 다 읽으면 사라지는 책 (마법서나 가면)
	public WndSchools( final Item source, final Hero hero ){
		super();
		int width = (int) Math.min( WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );

		IconTitle title = new IconTitle( new ItemSprite( source ), Messages.titleCase( Messages.get( this, "title" ) ) );
		title.setRect( 0, 0, width, 0 );
		add( title );

		RenderedTextBlock msg = PixelScene.renderTextBlock( Messages.get( this, "message" ), 6 );
		msg.maxWidth( width );
		msg.setPos( 0, title.bottom() + 4 );
		add( msg );

		float y = msg.bottom() + 4, w = (width - GAP) / 2f;
		//특수 전직의 자격을 얻었으면 맨 위에 금빛으로 (12-29)
		if (Awakening.open( hero )){
			RedButton b = new RedButton( Messages.titleCase( HeroSubClass.GRAND_MAGE.title() ), 8 ){
				@Override
				protected void onClick(){ ask( source, hero, School.GRAND ); }
			};
			b.icon( new HeroIcon( HeroSubClass.GRAND_MAGE ) );
			b.textColor( Awakening.GOLD );
			b.setRect( 0, y, width, BTN_H + 2 );
			add( b );
			y = b.bottom() + GAP * 2;
		}
		School[] all = School.basics();
		for (int i = 0; i < all.length; i++){
			final School s = all[i];
			String name = Messages.titleCase( s.sub.title() ).replace( "School of ", "" ).replace( "Tower of ", "" ).replace( " Society", "" );
			//긴 이름은 글자를 줄여 단추 안에 맞춤 (아이콘 16 + 여백)
			int size = 7;
			while (size > 4 && PixelScene.renderTextBlock( name, size ).width() > w - 24) size--;
			RedButton b = new RedButton( name, size ){
				@Override
				protected void onClick(){
					ask( source, hero, s );
				}
			};
			b.icon( new HeroIcon( s.sub ) );
			b.textColor( s.color );
			b.setRect( (i % 2) * (w + GAP), y + (i / 2) * (BTN_H + GAP), w, BTN_H );
			add( b );
		}
		resize( width, (int) (y + (all.length + 1) / 2 * (BTN_H + GAP) - GAP) );
	}

	private void ask( final Item source, final Hero hero, final School s ){
		HeroSubClass sub = s.sub;
		GameScene.show( new WndOptions( new HeroIcon( sub ), Messages.titleCase( sub.title() ), sub.desc() + "\n\n" + Messages.get( this, "sure" ),
				Messages.get( this, "yes" ), Messages.get( this, "no" ) ){
			@Override
			protected void onSelect( int index ){
				if (index != 0 || WndSchools.this.parent == null) return;
				WndSchools.this.hide();
				SchoolGrimoire.learn( hero, s, source );
			}
		} );
	}
}
