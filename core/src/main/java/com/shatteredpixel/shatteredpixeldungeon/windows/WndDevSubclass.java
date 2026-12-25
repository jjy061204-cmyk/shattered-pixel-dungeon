/*
 * Shattered Pixel Dungeon 모드: 테스터 리모컨의 전직 변경 창 (12-26)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.DevSubclass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.items.DevRemote;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;

import java.util.ArrayList;

public class WndDevSubclass extends Window {

	private static final int ROW = 18, INFO = 18;

	public WndDevSubclass( DevRemote remote, final Hero hero ){
		super();
		int width = (int) Math.min( PixelScene.landscape() ? 160 : 124, PixelScene.uiCamera.width - chrome.marginHor() );

		IconTitle title = new IconTitle( new ItemSprite( remote ), DevRemote.txt( "sub_title" ) );
		title.setRect( 0, 0, width, 0 );
		add( title );

		RenderedTextBlock msg = PixelScene.renderTextBlock( DevRemote.txt( "sub_msg" ), 6 );
		msg.maxWidth( width );
		msg.setPos( 0, title.bottom() + 3 );
		add( msg );

		ArrayList<HeroSubClass> all = DevSubclass.choices( hero );
		float top = msg.bottom() + 3;
		float room = PixelScene.uiCamera.height * 0.88f - chrome.marginVer() - top;
		float h = Math.min( all.size() * ROW + 1, Math.max( 3 * ROW, room ) );

		ScrollingListPane list = new ScrollingListPane();
		add( list );
		list.setRect( 0, top, width, h );
		HeroSubClass now = DevSubclass.now( hero );
		for (HeroSubClass s : all) list.addItem( new Row( hero, s, s == now ) );

		resize( width, (int) Math.ceil( top + h ) );
		list.setRect( 0, top, width, h );   //창 자리가 정해진 뒤 다시 맞춤
	}

	private static String label( HeroSubClass s ){
		return s == HeroSubClass.NONE ? DevRemote.txt( "sub_none" ) : Messages.titleCase( s.title() );
	}

	private class Row extends ScrollingListPane.ListItem {

		private final Hero hero;
		private final HeroSubClass sub;
		private final Image info;

		Row( Hero hero, HeroSubClass sub, boolean now ){
			super( sub == HeroSubClass.NONE ? Icons.get( Icons.CLOSE ) : new HeroIcon( sub ), now ? DevRemote.txt( "route_now", label( sub ) ) : label( sub ) );
			this.hero = hero;
			this.sub = sub;
			if (now) label.hardlight( TITLE_COLOR );
			if (sub == HeroSubClass.NONE) info = null;
			else add( info = Icons.get( Icons.INFO ) );
		}

		@Override
		protected void layout(){
			super.layout();
			if (info == null) return;
			info.x = x + width - INFO + (INFO - info.width()) / 2f;
			info.y = y + 1 + (height - 1 - info.height()) / 2f;
			PixelScene.align( info );
			label.maxWidth( (int) (width - 17 - INFO) );
			label.setPos( x + 17, y + (height - label.height()) / 2f );
			PixelScene.align( label );
		}

		@Override
		public boolean onClick( float px, float py ){
			if (!inside( px, py )) return false;
			if (info != null && px >= right() - INFO){
				GameScene.show( new WndInfoSubclass( hero.heroClass, sub ) );
				return true;
			}
			if (sub == DevSubclass.now( hero )) return true;
			hide();
			DevSubclass.change( hero, sub );
			GLog.p( sub == HeroSubClass.NONE ? DevRemote.txt( "sub_cleared" ) : DevRemote.txt( "sub_set", label( sub ) ) );
			if (hero.sprite != null) hero.sprite.showStatus( CharSprite.POSITIVE, label( sub ) );
			return true;
		}
	}
}
